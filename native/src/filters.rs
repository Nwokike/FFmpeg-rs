//! Filter, audio-chain and resampler surface.
//!
//! The high-level transcode API takes these as FFmpeg-style strings
//! (`-vf`, `-af`, `-filter_complex`). These classes expose the same parsers
//! and validation the engine uses, so a UI can check a graph and size an
//! output before starting a job.

use std::sync::Mutex;

use pyo3::prelude::*;

use rff_filter::{AudioFilterChain as RffAudioFilterChain, FilterChain as RffFilterChain};
use rff_resample::Resampler as RffResampler;

use crate::core_types::{ColorRange, PixelFormat};
use crate::errors;

#[pyclass(module = "remade_ffmpeg")]
pub struct FilterChain {
    // rff_filter::Filter is Send but not Sync; the mutex makes the Python class
    // safe to share between Python threads, which PyO3 requires.
    inner: Mutex<RffFilterChain>,
}

impl FilterChain {
    fn lock(&self) -> std::sync::MutexGuard<'_, RffFilterChain> {
        self.inner
            .lock()
            .unwrap_or_else(|poisoned| poisoned.into_inner())
    }
}

#[pymethods]
impl FilterChain {
    #[new]
    #[pyo3(signature = (spec=None))]
    fn new(spec: Option<String>) -> PyResult<Self> {
        let spec = spec.unwrap_or_default();
        Ok(Self {
            inner: Mutex::new(RffFilterChain::parse(&spec).map_err(errors::to_py_err)?),
        })
    }

    fn is_empty(&self) -> bool {
        self.lock().is_empty()
    }

    fn output_dims(&self, width: u32, height: u32) -> (u32, u32) {
        self.lock().output_dims(width, height)
    }

    fn output_color_range(&self) -> Option<ColorRange> {
        self.lock().output_color_range().map(ColorRange::from)
    }

    fn prepend_range_conversion(&mut self, to_full: bool) {
        self.lock().prepend_range_conversion(to_full);
    }

    fn set_source_color_range(&mut self, range: PyRef<'_, ColorRange>) {
        self.lock().set_source_color_range(range.inner);
    }

    fn __repr__(&self) -> String {
        format!("FilterChain(empty={})", self.lock().is_empty())
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct FilterComplex {
    overlay: Option<(u32, u32)>,
}

#[pymethods]
impl FilterComplex {
    #[new]
    fn new(spec: String) -> PyResult<Self> {
        let parsed = rff_filter::FilterComplex::parse(&spec).map_err(errors::to_py_err)?;
        Ok(Self {
            overlay: parsed.overlay,
        })
    }

    #[getter]
    fn overlay(&self) -> Option<(u32, u32)> {
        self.overlay
    }

    fn __repr__(&self) -> String {
        format!("FilterComplex(overlay={:?})", self.overlay)
    }
}

#[pyclass(module = "remade_ffmpeg")]
pub struct AudioFilterChain {
    inner: RffAudioFilterChain,
}

#[pymethods]
impl AudioFilterChain {
    #[new]
    #[pyo3(signature = (spec=None))]
    fn new(spec: Option<String>) -> PyResult<Self> {
        let spec = spec.unwrap_or_default();
        Ok(Self {
            inner: RffAudioFilterChain::parse(&spec).map_err(errors::to_py_err)?,
        })
    }

    fn is_empty(&self) -> bool {
        self.inner.is_empty()
    }

    fn resample_target(&self) -> Option<u32> {
        self.inner.resample_target()
    }

    fn __repr__(&self) -> String {
        format!(
            "AudioFilterChain(empty={}, resample_target={:?})",
            self.inner.is_empty(),
            self.inner.resample_target()
        )
    }
}

#[pyclass(module = "remade_ffmpeg")]
pub struct Resampler {
    inner: RffResampler,
}

#[pymethods]
impl Resampler {
    #[new]
    fn new(input_rate: u32, output_rate: u32, channels: u16) -> Self {
        Self {
            inner: RffResampler::new(input_rate, output_rate, channels),
        }
    }

    #[getter]
    fn out_rate(&self) -> u32 {
        self.inner.out_rate()
    }

    #[getter]
    fn channels(&self) -> u16 {
        self.inner.channels()
    }

    /// Resample one block of interleaved f32 samples.
    fn process(&mut self, input: Vec<f32>) -> Vec<f32> {
        self.inner.process(&input)
    }

    /// Flush the FIR tail after the last block.
    fn finish(&mut self) -> Vec<f32> {
        self.inner.finish()
    }

    fn force_scalar_oracle(&mut self) {
        self.inner.force_scalar_oracle();
    }

    fn __repr__(&self) -> String {
        format!(
            "Resampler(out_rate={}, channels={})",
            self.inner.out_rate(),
            self.inner.channels()
        )
    }
}

/// Whether the engine can convert one pixel format into another.
#[pyfunction]
fn can_convert(from: PyRef<'_, PixelFormat>, to: PyRef<'_, PixelFormat>) -> bool {
    rff_filter::can_convert(from.inner, to.inner)
}

pub fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<FilterChain>()?;
    m.add_class::<FilterComplex>()?;
    m.add_class::<AudioFilterChain>()?;
    m.add_class::<Resampler>()?;
    m.add_function(wrap_pyfunction!(can_convert, m)?)?;
    Ok(())
}
