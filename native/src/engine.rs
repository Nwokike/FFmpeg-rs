use std::path::Path;
use std::sync::Arc;

use pyo3::prelude::*;

use rff::core::{CodecId as RffCodecId, Dictionary as RffDictionary};
use rff::transcode::{InputSpec, OutputSpec, StreamCodec, TranscodeSpec};

use crate::core_types::{
    Chapter, CodecInfo, Dictionary, FormatInfo, FormatSupport, MediaInfo, Plan, SourceStream,
    Stream,
};
use crate::errors;
use crate::spec::{SelfTestReport, TranscodeReport, TranscodeSpec as PyTranscodeSpec};

#[pyclass(module = "remade_ffmpeg")]
pub struct Engine {
    pub(crate) inner: Arc<rff::Engine>,
}

#[pymethods]
impl Engine {
    #[new]
    fn new() -> Self {
        Self {
            inner: Arc::new(rff::Engine::new()),
        }
    }

    fn codecs(&self) -> Vec<CodecInfo> {
        self.inner.codecs.iter().map(CodecInfo::from).collect()
    }

    fn formats(&self) -> Vec<FormatInfo> {
        self.inner.formats.iter().map(FormatInfo::from).collect()
    }

    fn format_matrix(&self) -> Vec<FormatSupport> {
        rff::targets::matrix(self.inner.as_ref())
            .iter()
            .map(FormatSupport::from)
            .collect()
    }

    fn readable_extensions(&self) -> Vec<String> {
        rff::targets::readable_extensions(&self.inner.formats)
            .iter()
            .map(|value| value.to_string())
            .collect()
    }

    fn codec_info(&self, name: &str) -> PyResult<CodecInfo> {
        if let Some(codec) = self.inner.codecs.by_name(name) {
            return Ok(CodecInfo::from(codec));
        }
        let id = RffCodecId::from_name(name)
            .ok_or_else(|| errors::invalid_option(format!("unknown codec `{name}`")))?;
        self.inner
            .codecs
            .by_id(id)
            .map(CodecInfo::from)
            .ok_or_else(|| errors::codec_not_found(format!("codec `{name}` not registered")))
    }

    fn format_info(&self, name_or_ext: &str) -> PyResult<FormatInfo> {
        self.inner
            .formats
            .by_name(name_or_ext)
            .or_else(|| self.inner.formats.by_extension(name_or_ext))
            .map(FormatInfo::from)
            .ok_or_else(|| errors::format_not_found(format!("unknown container `{name_or_ext}`")))
    }

    fn probe(&self, py: Python<'_>, path: String) -> PyResult<MediaInfo> {
        let engine = Arc::clone(&self.inner);
        py.detach(move || rff::probe::probe(engine.as_ref(), Path::new(&path)))
            .map(|info| MediaInfo::from(&info))
            .map_err(errors::to_py_err)
    }

    fn probe_with_metadata(
        &self,
        py: Python<'_>,
        path: String,
    ) -> PyResult<(MediaInfo, Vec<Dictionary>)> {
        let engine = Arc::clone(&self.inner);
        py.detach(move || rff::probe::probe_with_metadata(engine.as_ref(), Path::new(&path)))
            .map(|(info, metadata)| {
                (
                    MediaInfo::from(&info),
                    metadata
                        .into_iter()
                        .map(Dictionary::from_engine)
                        .collect::<Vec<_>>(),
                )
            })
            .map_err(errors::to_py_err)
    }

    fn probe_with_chapters(
        &self,
        py: Python<'_>,
        path: String,
    ) -> PyResult<(MediaInfo, Vec<Dictionary>, Vec<Chapter>)> {
        let engine = Arc::clone(&self.inner);
        py.detach(move || rff::probe::probe_with_chapters(engine.as_ref(), Path::new(&path)))
            .map(|(info, metadata, chapters)| {
                (
                    MediaInfo::from(&info),
                    metadata
                        .into_iter()
                        .map(Dictionary::from_engine)
                        .collect::<Vec<_>>(),
                    chapters.iter().map(Chapter::from).collect::<Vec<_>>(),
                )
            })
            .map_err(errors::to_py_err)
    }

    fn streams(&self, py: Python<'_>, path: String) -> PyResult<Vec<Stream>> {
        let engine = Arc::clone(&self.inner);
        py.detach(move || {
            let (info, _, _) = rff::probe::probe_with_chapters(engine.as_ref(), Path::new(&path))?;
            let mut demuxer = open_demuxer(engine.as_ref(), &path, &info.format_name)
                .map_err(rff::core::Error::Option)?;
            let streams = demuxer.read_header()?;
            Ok::<_, rff::core::Error>(streams)
        })
        .map(|streams| streams.iter().map(Stream::from).collect())
        .map_err(errors::to_py_err)
    }

    fn targets(&self, py: Python<'_>, path: String) -> PyResult<Plan> {
        let engine = Arc::clone(&self.inner);
        py.detach(move || rff::targets::targets(engine.as_ref(), Path::new(&path)))
            .map(|plan| Plan::from(&plan))
            .map_err(errors::to_py_err)
    }

    fn targets_for_streams(
        &self,
        py: Python<'_>,
        streams: Vec<Py<SourceStream>>,
    ) -> PyResult<Plan> {
        let source = streams
            .iter()
            .map(|stream| {
                let stream = stream.borrow(py);
                rff::targets::SourceStream::new(
                    stream.index,
                    stream.media_type.inner,
                    stream.codec_id.inner,
                )
            })
            .collect::<Vec<_>>();
        let plan = rff::targets::for_streams(self.inner.as_ref(), &source);
        Ok(Plan::from(&plan))
    }

    fn matrix(&self) -> Vec<FormatSupport> {
        self.format_matrix()
    }

    /// Whether the engine can convert one pixel format into another.
    fn can_convert(
        &self,
        from: PyRef<'_, crate::core_types::PixelFormat>,
        to: PyRef<'_, crate::core_types::PixelFormat>,
    ) -> bool {
        rff_filter::can_convert(from.inner, to.inner)
    }

    fn transcode(&self, py: Python<'_>, spec: Py<PyTranscodeSpec>) -> PyResult<TranscodeReport> {
        let spec = spec.borrow(py).to_engine()?;
        let engine = Arc::clone(&self.inner);
        py.detach(move || rff::transcode::run(engine.as_ref(), &spec))
            .map(|report| TranscodeReport::from(&report))
            .map_err(errors::to_py_err)
    }

    fn self_test(&self, py: Python<'_>, directory: String) -> PyResult<SelfTestReport> {
        let engine = Arc::clone(&self.inner);
        let directory = if directory.is_empty() {
            std::env::temp_dir()
        } else {
            std::path::PathBuf::from(directory)
        };
        Ok(py.detach(move || run_self_test(engine.as_ref(), &directory)))
    }

    fn __repr__(&self) -> String {
        format!(
            "Engine(codecs={}, formats={})",
            self.inner.codecs.len(),
            self.inner.formats.len()
        )
    }
}

fn open_demuxer(
    engine: &rff::Engine,
    path: &str,
    format_name: &str,
) -> Result<Box<dyn rff::format::Demuxer>, String> {
    if rff_io::is_stream(path) {
        let reader = rff_io::open(path).map_err(|error| error.to_string())?;
        engine
            .formats
            .open_demuxer(format_name, reader)
            .map_err(|error| error.to_string())
    } else {
        let file = std::fs::File::open(path).map_err(|error| error.to_string())?;
        let seekable: Box<dyn rff::format::ReadSeek + Send> = Box::new(file);
        engine
            .formats
            .open_demuxer_seekable(format_name, seekable)
            .map_err(|error| error.to_string())
    }
}

fn write_wav(path: &Path) -> std::io::Result<()> {
    let sample_rate = 8_000u32;
    let channels = 1u16;
    let bits = 16u16;
    let samples: Vec<i16> = (0..800)
        .map(|i| ((i as f32 * 0.12).sin() * 10_000.0) as i16)
        .collect();
    let data_len = (samples.len() * 2) as u32;

    let mut bytes = Vec::new();
    bytes.extend(b"RIFF");
    bytes.extend((36 + data_len).to_le_bytes());
    bytes.extend(b"WAVE");
    bytes.extend(b"fmt ");
    bytes.extend(16u32.to_le_bytes());
    bytes.extend(1u16.to_le_bytes());
    bytes.extend(channels.to_le_bytes());
    bytes.extend(sample_rate.to_le_bytes());
    bytes.extend((sample_rate * channels as u32 * 2).to_le_bytes());
    bytes.extend((channels * 2).to_le_bytes());
    bytes.extend(bits.to_le_bytes());
    bytes.extend(b"data");
    bytes.extend(data_len.to_le_bytes());
    for sample in samples {
        bytes.extend(sample.to_le_bytes());
    }
    std::fs::write(path, bytes)
}

fn run_self_test(engine: &rff::Engine, directory: &Path) -> SelfTestReport {
    let mut steps = Vec::new();
    let mut errors = Vec::new();

    if let Err(error) = std::fs::create_dir_all(directory) {
        return SelfTestReport::new(
            false,
            steps,
            vec![format!("create self-test directory: {error}")],
        );
    }

    let stamp = std::process::id();
    let wav = directory.join(format!("remade-ffmpeg-selftest-{stamp}.wav"));
    let flac = directory.join(format!("remade-ffmpeg-selftest-{stamp}.flac"));
    let _ = std::fs::remove_file(&wav);
    let _ = std::fs::remove_file(&flac);

    if let Err(error) = write_wav(&wav) {
        errors.push(format!("write synthetic WAV: {error}"));
        return SelfTestReport::new(false, steps, errors);
    }
    steps.push("synthetic WAV created".into());

    match rff::probe::probe(engine, &wav) {
        Ok(info) if info.format_name == "wav" && !info.streams.is_empty() => {
            steps.push(format!("probe: wav, {} stream(s)", info.streams.len()));
        }
        Ok(info) => errors.push(format!(
            "probe returned format `{}` with {} streams",
            info.format_name,
            info.streams.len()
        )),
        Err(error) => errors.push(format!("probe failed: {error}")),
    }

    match rff::targets::targets(engine, &wav) {
        Ok(plan) if plan.targets.iter().any(|target| target.format == "flac") => {
            steps.push(format!("targets: {} container(s)", plan.targets.len()));
        }
        Ok(plan) => errors.push(format!(
            "targets did not include flac ({} targets)",
            plan.targets.len()
        )),
        Err(error) => errors.push(format!("targets failed: {error}")),
    }

    let spec = TranscodeSpec {
        inputs: vec![InputSpec {
            path: wav.clone(),
            format: None,
        }],
        outputs: vec![OutputSpec {
            path: flac.clone(),
            format: Some("flac".into()),
            audio_codec: Some(StreamCodec {
                codec: RffCodecId::Flac,
                options: RffDictionary::new(),
                sample_format: None,
            }),
            overwrite: true,
            ..Default::default()
        }],
    };

    match rff::transcode::run(engine, &spec) {
        Ok(report) if flac.exists() => {
            steps.push(format!(
                "transcode: {} packet(s), {} frame(s)",
                report.packets_written, report.frames_decoded
            ));
        }
        Ok(_) => errors.push("transcode returned but wrote no output".into()),
        Err(error) => errors.push(format!("transcode failed: {error}")),
    }

    if flac.exists() {
        match rff::probe::probe(engine, &flac) {
            Ok(info) => steps.push(format!("re-probe: {}", info.format_name)),
            Err(error) => errors.push(format!("re-probe failed: {error}")),
        }
    }

    let _ = std::fs::remove_file(&wav);
    let _ = std::fs::remove_file(&flac);

    SelfTestReport::new(errors.is_empty(), steps, errors)
}

pub fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<Engine>()?;
    Ok(())
}
