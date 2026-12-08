use std::path::Path;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::time::{Duration, Instant};

use pyo3::prelude::*;

use rff::core::{Error, Result as RffResult};
use rff::format::{Demuxer, Muxer};
use rff::transcode::TranscodeReport as RffTranscodeReport;

use crate::engine::Engine;
use crate::errors;
use crate::spec::TranscodeReport;

#[pyclass(module = "remade_ffmpeg")]
pub struct RemuxJob {
    engine: Arc<rff::Engine>,
    input: String,
    output: String,
    format: Option<String>,
    overwrite: bool,
    cancel: Arc<AtomicBool>,
}

#[pymethods]
impl RemuxJob {
    #[new]
    #[pyo3(signature = (engine, input, output, format=None, overwrite=false))]
    fn new(
        engine: PyRef<'_, Engine>,
        input: String,
        output: String,
        format: Option<String>,
        overwrite: bool,
    ) -> Self {
        Self {
            engine: Arc::clone(&engine.inner),
            input,
            output,
            format,
            overwrite,
            cancel: Arc::new(AtomicBool::new(false)),
        }
    }

    /// Request cancellation. Safe to call from another Python thread.
    fn cancel(&self) {
        self.cancel.store(true, Ordering::SeqCst);
    }

    /// Run the stream-copy remux. `progress` is called with a float in
    /// `[0, 1]`. Raises on engine failure or cancellation.
    #[pyo3(signature = (progress=None))]
    fn run(&self, py: Python<'_>, progress: Option<Py<PyAny>>) -> PyResult<TranscodeReport> {
        let engine = Arc::clone(&self.engine);
        let input = self.input.clone();
        let output = self.output.clone();
        let format = self.format.clone();
        let overwrite = self.overwrite;
        let cancel = Arc::clone(&self.cancel);

        py.detach(move || {
            run_remux(
                engine.as_ref(),
                &input,
                &output,
                format,
                overwrite,
                &cancel,
                progress,
            )
        })
        .map(|report| TranscodeReport::from(&report))
        .map_err(errors::remade_error)
    }

    fn __repr__(&self) -> String {
        format!(
            "RemuxJob(input={:?}, output={:?}, format={:?})",
            self.input, self.output, self.format
        )
    }
}

fn open_input(engine: &rff::Engine, path: &str) -> RffResult<Box<dyn Demuxer>> {
    let (info, _, _) = rff::probe::probe_with_chapters(engine, Path::new(path))?;
    let format_name = info.format_name;
    if rff_io::is_stream(path) {
        let reader = rff_io::open(path)?;
        engine.formats.open_demuxer(&format_name, reader)
    } else {
        let file = std::fs::File::open(path)?;
        let seekable: Box<dyn rff::format::ReadSeek + Send> = Box::new(file);
        engine.formats.open_demuxer_seekable(&format_name, seekable)
    }
}

fn output_format(engine: &rff::Engine, output: &str, format: Option<&str>) -> RffResult<String> {
    if let Some(name) = format {
        return engine
            .formats
            .by_name(name)
            .filter(|item| item.can_mux())
            .map(|item| item.name.to_string())
            .ok_or_else(|| Error::MuxerNotFound(name.to_string()));
    }
    let extension = Path::new(output)
        .extension()
        .and_then(|ext| ext.to_str())
        .ok_or_else(|| Error::Option("output path has no extension".into()))?;
    engine
        .formats
        .by_extension(extension)
        .filter(|item| item.can_mux())
        .map(|item| item.name.to_string())
        .ok_or_else(|| Error::MuxerNotFound(extension.to_string()))
}

fn report_progress(progress: &Option<Py<PyAny>>, ratio: f64) {
    if let Some(callback) = progress {
        Python::attach(|py| {
            let _ = callback.bind(py).call1((ratio,));
        });
    }
}

fn run_remux(
    engine: &rff::Engine,
    input: &str,
    output: &str,
    format: Option<String>,
    overwrite: bool,
    cancel: &AtomicBool,
    progress: Option<Py<PyAny>>,
) -> std::result::Result<RffTranscodeReport, String> {
    if !overwrite && Path::new(output).exists() {
        return Err(format!("{} already exists (enable overwrite)", output));
    }

    let mut demuxer = open_input(engine, input).map_err(|error| error.to_string())?;
    let streams = demuxer.read_header().map_err(|error| error.to_string())?;
    if streams.is_empty() {
        return Err("input has no streams".into());
    }

    let output_format =
        output_format(engine, output, format.as_deref()).map_err(|error| error.to_string())?;

    let mut muxer: Box<dyn Muxer> =
        match rff_io::create_seekable(output).map_err(|error| error.to_string())? {
            Some(file) => engine
                .formats
                .open_muxer_seekable(&output_format, Box::new(file))
                .map_err(|error| error.to_string())?,
            None => engine
                .formats
                .open_muxer(
                    &output_format,
                    rff_io::create(output).map_err(|error| error.to_string())?,
                )
                .map_err(|error| error.to_string())?,
        };

    muxer
        .write_header(&streams)
        .map_err(|error| error.to_string())?;
    if let Some(metadata) = demuxer.metadata() {
        muxer.set_metadata(metadata);
    }
    if !demuxer.chapters().is_empty() {
        muxer.set_chapters(demuxer.chapters());
    }

    let total_seconds = streams
        .iter()
        .filter_map(|stream| {
            stream
                .duration
                .map(|duration| duration as f64 * stream.time_base.as_f64())
        })
        .fold(0.0_f64, f64::max);

    let mut report = RffTranscodeReport::default();
    report_progress(&progress, 0.0);
    let mut last_progress = Instant::now();

    loop {
        if cancel.load(Ordering::SeqCst) {
            drop(muxer);
            let _ = std::fs::remove_file(output);
            return Err("cancelled".into());
        }

        let packet = match demuxer.read_packet() {
            Ok(packet) => packet,
            Err(Error::Eof) => break,
            Err(Error::Again) => continue,
            Err(error) => return Err(error.to_string()),
        };

        muxer
            .write_packet(&packet)
            .map_err(|error| error.to_string())?;
        report.packets_written += 1;

        if total_seconds > 0.0 {
            if let Some(pts) = packet.pts {
                let seconds = pts as f64 * packet.time_base.as_f64();
                let ratio = (seconds / total_seconds).clamp(0.0, 0.99);
                if ratio >= 0.99 || last_progress.elapsed() >= Duration::from_millis(100) {
                    report_progress(&progress, ratio);
                    last_progress = Instant::now();
                }
            }
        }
    }

    muxer.write_trailer().map_err(|error| error.to_string())?;
    report_progress(&progress, 1.0);
    Ok(report)
}

pub fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<RemuxJob>()?;
    Ok(())
}
