use std::path::PathBuf;

use pyo3::prelude::*;
use pyo3::types::PyDict;

use rff::core::CodecId as RffCodecId;
use rff::transcode::{
    InputSpec as RffInputSpec, MapSelector as RffMapSelector, MapSpec as RffMapSpec,
    OutputSpec as RffOutputSpec, StreamCodec as RffStreamCodec,
    TranscodeReport as RffTranscodeReport, TranscodeSpec as RffTranscodeSpec,
};

use crate::core_types::{CodecId, Dictionary, MediaType, SampleFormat};
use crate::errors;

#[pyclass(module = "remade_ffmpeg")]
#[derive(Clone, Debug)]
pub struct StreamCodec {
    codec: CodecId,
    options: Dictionary,
    sample_format: Option<SampleFormat>,
}

#[pymethods]
impl StreamCodec {
    #[new]
    #[pyo3(signature = (codec, options=None, sample_format=None))]
    fn new(
        codec: PyRef<'_, CodecId>,
        options: Option<&Bound<'_, PyDict>>,
        sample_format: Option<String>,
    ) -> PyResult<Self> {
        let codec = *codec;
        let mut dictionary = Dictionary::default();
        if let Some(options) = options {
            for (key, value) in options.iter() {
                dictionary.set_pair(key.extract::<String>()?, value.extract::<String>()?);
            }
        }
        let sample_format = match sample_format {
            Some(name) => Some(SampleFormat::parse(&name).ok_or_else(|| {
                errors::invalid_option(format!("unknown sample format `{name}`"))
            })?),
            None => None,
        };
        Ok(Self {
            codec,
            options: dictionary,
            sample_format,
        })
    }

    #[getter]
    fn codec(&self) -> CodecId {
        self.codec
    }

    #[getter]
    fn options(&self) -> Dictionary {
        self.options.clone()
    }

    #[getter]
    fn sample_format(&self) -> Option<SampleFormat> {
        self.sample_format
    }

    fn __repr__(&self) -> String {
        format!("StreamCodec(codec={:?})", self.codec.name_str())
    }
}

impl StreamCodec {
    pub(crate) fn to_engine(&self) -> PyResult<RffStreamCodec> {
        Ok(RffStreamCodec {
            codec: self.codec.inner,
            options: self.options.to_engine(),
            sample_format: self.sample_format.map(|format| format.inner),
        })
    }
}

#[pyclass(module = "remade_ffmpeg")]
#[derive(Clone, Debug)]
pub struct InputSpec {
    path: String,
    format: Option<String>,
}

#[pymethods]
impl InputSpec {
    #[new]
    #[pyo3(signature = (path, format=None))]
    fn new(path: String, format: Option<String>) -> Self {
        Self { path, format }
    }

    #[getter]
    fn path(&self) -> String {
        self.path.clone()
    }

    #[getter]
    fn format(&self) -> Option<String> {
        self.format.clone()
    }

    fn __repr__(&self) -> String {
        format!("InputSpec(path={:?}, format={:?})", self.path, self.format)
    }
}

impl InputSpec {
    pub(crate) fn to_engine(&self) -> RffInputSpec {
        RffInputSpec {
            path: PathBuf::from(&self.path),
            format: self.format.clone(),
        }
    }
}

#[pyclass(module = "remade_ffmpeg")]
#[derive(Clone, Debug)]
pub struct MapSpec {
    input: usize,
    selector: String,
}

#[pymethods]
impl MapSpec {
    #[new]
    fn new(input: usize, selector: String) -> Self {
        Self { input, selector }
    }

    #[getter]
    fn input(&self) -> usize {
        self.input
    }

    #[getter]
    fn selector(&self) -> String {
        self.selector.clone()
    }

    fn __repr__(&self) -> String {
        format!(
            "MapSpec(input={}, selector={:?})",
            self.input, self.selector
        )
    }
}

impl MapSpec {
    pub(crate) fn to_engine(&self) -> PyResult<RffMapSpec> {
        let selector = match self.selector.as_str() {
            "all" => RffMapSelector::All,
            "video" | "v" => RffMapSelector::Kind(rff::core::MediaType::Video),
            "audio" | "a" => RffMapSelector::Kind(rff::core::MediaType::Audio),
            "subtitle" | "s" => RffMapSelector::Kind(rff::core::MediaType::Subtitle),
            "data" | "d" => RffMapSelector::Kind(rff::core::MediaType::Data),
            "attachment" | "t" => RffMapSelector::Kind(rff::core::MediaType::Attachment),
            value => value
                .parse::<usize>()
                .map(RffMapSelector::Index)
                .map_err(|_| errors::invalid_option(format!("unknown map selector `{value}`")))?,
        };
        Ok(RffMapSpec {
            input: self.input,
            selector,
        })
    }
}

#[pyclass(module = "remade_ffmpeg")]
#[derive(Clone, Debug)]
pub struct OutputSpec {
    path: String,
    format: Option<String>,
    video_codec: Option<StreamCodec>,
    audio_codec: Option<StreamCodec>,
    subtitle_codec: Option<CodecId>,
    video_filters: Option<String>,
    filter_complex: Option<String>,
    maps: Vec<MapSpec>,
    disabled: Vec<MediaType>,
    overwrite: bool,
    max_video_frames: Option<u64>,
    trim_start: Option<f64>,
    trim_end: Option<f64>,
    frame_rate: Option<(u32, u32)>,
    audio_rate: Option<u32>,
    audio_channels: Option<u16>,
    audio_filters: Option<String>,
    metadata: Dictionary,
    format_options: Dictionary,
    pixel_format: Option<String>,
}

#[pymethods]
impl OutputSpec {
    #[new]
    #[pyo3(signature = (path, *, format=None, video_codec=None, audio_codec=None, subtitle_codec=None, video_filters=None, filter_complex=None, maps=None, disabled=None, overwrite=false, max_video_frames=None, trim_start=None, trim_end=None, frame_rate=None, audio_rate=None, audio_channels=None, audio_filters=None, metadata=None, format_options=None, pixel_format=None))]
    #[allow(clippy::too_many_arguments)]
    fn new(
        py: Python<'_>,
        path: String,
        format: Option<String>,
        video_codec: Option<Py<StreamCodec>>,
        audio_codec: Option<Py<StreamCodec>>,
        subtitle_codec: Option<String>,
        video_filters: Option<String>,
        filter_complex: Option<String>,
        maps: Option<Vec<Py<MapSpec>>>,
        disabled: Option<Vec<String>>,
        overwrite: bool,
        max_video_frames: Option<u64>,
        trim_start: Option<f64>,
        trim_end: Option<f64>,
        frame_rate: Option<(u32, u32)>,
        audio_rate: Option<u32>,
        audio_channels: Option<u16>,
        audio_filters: Option<String>,
        metadata: Option<&Bound<'_, PyDict>>,
        format_options: Option<&Bound<'_, PyDict>>,
        pixel_format: Option<String>,
    ) -> PyResult<Self> {
        let video_codec = video_codec.map(|codec| codec.borrow(py).clone());
        let audio_codec = audio_codec.map(|codec| codec.borrow(py).clone());
        let subtitle_codec = match subtitle_codec.as_deref() {
            Some(name) => Some(RffCodecId::from_name(name).map(CodecId::from).ok_or_else(
                || errors::invalid_option(format!("unknown subtitle codec `{name}`")),
            )?),
            None => None,
        };
        let maps = maps
            .unwrap_or_default()
            .iter()
            .map(|item| item.borrow(py).clone())
            .collect();
        let disabled = disabled
            .unwrap_or_default()
            .iter()
            .map(|name| MediaType::parse(name))
            .collect::<PyResult<Vec<_>>>()?;
        let metadata = match metadata {
            Some(dict) => {
                let mut result = Dictionary::default();
                for (key, value) in dict.iter() {
                    result.set_pair(key.extract::<String>()?, value.extract::<String>()?);
                }
                result
            }
            None => Dictionary::default(),
        };
        let format_options = match format_options {
            Some(dict) => {
                let mut result = Dictionary::default();
                for (key, value) in dict.iter() {
                    result.set_pair(key.extract::<String>()?, value.extract::<String>()?);
                }
                result
            }
            None => Dictionary::default(),
        };
        Ok(Self {
            path,
            format,
            video_codec,
            audio_codec,
            subtitle_codec,
            video_filters,
            filter_complex,
            maps,
            disabled,
            overwrite,
            max_video_frames,
            trim_start,
            trim_end,
            frame_rate,
            audio_rate,
            audio_channels,
            audio_filters,
            metadata,
            format_options,
            pixel_format,
        })
    }

    #[getter]
    fn path(&self) -> String {
        self.path.clone()
    }

    #[getter]
    fn format(&self) -> Option<String> {
        self.format.clone()
    }

    #[getter]
    fn video_codec(&self) -> Option<StreamCodec> {
        self.video_codec.clone()
    }

    #[getter]
    fn audio_codec(&self) -> Option<StreamCodec> {
        self.audio_codec.clone()
    }

    #[getter]
    fn subtitle_codec(&self) -> Option<CodecId> {
        self.subtitle_codec
    }

    #[getter]
    fn video_filters(&self) -> Option<String> {
        self.video_filters.clone()
    }

    #[getter]
    fn filter_complex(&self) -> Option<String> {
        self.filter_complex.clone()
    }

    #[getter]
    fn maps(&self) -> Vec<MapSpec> {
        self.maps.clone()
    }

    #[getter]
    fn disabled(&self) -> Vec<MediaType> {
        self.disabled.clone()
    }

    #[getter]
    fn overwrite(&self) -> bool {
        self.overwrite
    }

    #[getter]
    fn max_video_frames(&self) -> Option<u64> {
        self.max_video_frames
    }

    #[getter]
    fn trim_start(&self) -> Option<f64> {
        self.trim_start
    }

    #[getter]
    fn trim_end(&self) -> Option<f64> {
        self.trim_end
    }

    #[getter]
    fn frame_rate(&self) -> Option<(u32, u32)> {
        self.frame_rate
    }

    #[getter]
    fn audio_rate(&self) -> Option<u32> {
        self.audio_rate
    }

    #[getter]
    fn audio_channels(&self) -> Option<u16> {
        self.audio_channels
    }

    #[getter]
    fn audio_filters(&self) -> Option<String> {
        self.audio_filters.clone()
    }

    #[getter]
    fn metadata(&self) -> Dictionary {
        self.metadata.clone()
    }

    #[getter]
    fn format_options(&self) -> Dictionary {
        self.format_options.clone()
    }

    #[getter]
    fn pixel_format(&self) -> Option<String> {
        self.pixel_format.clone()
    }

    fn __repr__(&self) -> String {
        format!("OutputSpec(path={:?}, format={:?})", self.path, self.format)
    }
}

impl OutputSpec {
    pub(crate) fn to_engine(&self) -> PyResult<RffOutputSpec> {
        let pixel_format =
            match self.pixel_format.as_deref() {
                Some(name) => Some(rff::core::PixelFormat::from_name(name).ok_or_else(|| {
                    errors::invalid_option(format!("unknown pixel format `{name}`"))
                })?),
                None => None,
            };
        Ok(RffOutputSpec {
            path: PathBuf::from(&self.path),
            format: self.format.clone(),
            video_codec: match &self.video_codec {
                Some(codec) => Some(codec.to_engine()?),
                None => None,
            },
            audio_codec: match &self.audio_codec {
                Some(codec) => Some(codec.to_engine()?),
                None => None,
            },
            subtitle_codec: self.subtitle_codec.map(|codec| codec.inner),
            video_filters: self.video_filters.clone(),
            filter_complex: self.filter_complex.clone(),
            maps: self
                .maps
                .iter()
                .map(MapSpec::to_engine)
                .collect::<PyResult<Vec<_>>>()?,
            disabled: self.disabled.iter().map(|media| media.inner).collect(),
            overwrite: self.overwrite,
            max_video_frames: self.max_video_frames,
            trim_start: self.trim_start,
            trim_end: self.trim_end,
            frame_rate: self.frame_rate,
            audio_rate: self.audio_rate,
            audio_channels: self.audio_channels,
            audio_filters: self.audio_filters.clone(),
            metadata: self.metadata.to_engine(),
            format_options: self.format_options.to_engine(),
            pixel_format,
        })
    }
}

#[pyclass(module = "remade_ffmpeg")]
#[derive(Clone, Debug)]
pub struct TranscodeSpec {
    inputs: Vec<InputSpec>,
    outputs: Vec<OutputSpec>,
}

#[pymethods]
impl TranscodeSpec {
    #[new]
    fn new(
        py: Python<'_>,
        inputs: Vec<Py<InputSpec>>,
        outputs: Vec<Py<OutputSpec>>,
    ) -> PyResult<Self> {
        Ok(Self {
            inputs: inputs.iter().map(|item| item.borrow(py).clone()).collect(),
            outputs: outputs.iter().map(|item| item.borrow(py).clone()).collect(),
        })
    }

    #[getter]
    fn inputs(&self) -> Vec<InputSpec> {
        self.inputs.clone()
    }

    #[getter]
    fn outputs(&self) -> Vec<OutputSpec> {
        self.outputs.clone()
    }

    fn __repr__(&self) -> String {
        format!(
            "TranscodeSpec(inputs={}, outputs={})",
            self.inputs.len(),
            self.outputs.len()
        )
    }
}

impl TranscodeSpec {
    pub(crate) fn to_engine(&self) -> PyResult<RffTranscodeSpec> {
        Ok(RffTranscodeSpec {
            inputs: self.inputs.iter().map(InputSpec::to_engine).collect(),
            outputs: self
                .outputs
                .iter()
                .map(OutputSpec::to_engine)
                .collect::<PyResult<Vec<_>>>()?,
        })
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug, Default)]
pub struct TranscodeReport {
    #[pyo3(get)]
    packets_written: u64,
    #[pyo3(get)]
    frames_decoded: u64,
    #[pyo3(get)]
    warnings: Vec<String>,
}

#[pymethods]
impl TranscodeReport {
    fn __repr__(&self) -> String {
        format!(
            "TranscodeReport(packets_written={}, frames_decoded={}, warnings={})",
            self.packets_written,
            self.frames_decoded,
            self.warnings.len()
        )
    }
}

impl From<&RffTranscodeReport> for TranscodeReport {
    fn from(value: &RffTranscodeReport) -> Self {
        Self {
            packets_written: value.packets_written,
            frames_decoded: value.frames_decoded,
            warnings: value.warnings.clone(),
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug, Default)]
pub struct SelfTestReport {
    #[pyo3(get)]
    passed: bool,
    #[pyo3(get)]
    steps: Vec<String>,
    #[pyo3(get)]
    errors: Vec<String>,
}

impl SelfTestReport {
    pub(crate) fn new(passed: bool, steps: Vec<String>, errors: Vec<String>) -> Self {
        Self {
            passed,
            steps,
            errors,
        }
    }
}

#[pymethods]
impl SelfTestReport {
    fn __repr__(&self) -> String {
        format!(
            "SelfTestReport(passed={}, steps={}, errors={})",
            self.passed,
            self.steps.len(),
            self.errors.len()
        )
    }
}

pub fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<StreamCodec>()?;
    m.add_class::<InputSpec>()?;
    m.add_class::<MapSpec>()?;
    m.add_class::<OutputSpec>()?;
    m.add_class::<TranscodeSpec>()?;
    m.add_class::<TranscodeReport>()?;
    m.add_class::<SelfTestReport>()?;
    Ok(())
}
