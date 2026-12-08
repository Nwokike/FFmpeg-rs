use pyo3::prelude::*;
use pyo3::types::PyDict;

use rff::codec::Codec as RffCodec;
use rff::core::{
    CodecId as RffCodecId, ColorInfo as RffColorInfo, ColorRange as RffColorRange,
    ContentLightLevel as RffContentLightLevel, MediaType as RffMediaType,
    PixelFormat as RffPixelFormat, Rational as RffRational, SampleFormat as RffSampleFormat,
};
use rff::format::{
    Chapter as RffChapter, Disposition as RffDisposition, Format as RffFormat,
    MuxCaps as RffMuxCaps, Stream as RffStream,
};

use crate::errors;

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Rational {
    #[pyo3(get)]
    pub num: i32,
    #[pyo3(get)]
    pub den: i32,
}

#[pymethods]
impl Rational {
    #[new]
    fn new(num: i32, den: i32) -> Self {
        Self { num, den }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn ZERO() -> Rational {
        Rational { num: 0, den: 1 }
    }

    fn as_f64(&self) -> f64 {
        RffRational::new(self.num, self.den).as_f64()
    }

    fn inverse(&self) -> Rational {
        let value = RffRational::new(self.num, self.den).inverse();
        Rational {
            num: value.num,
            den: value.den,
        }
    }

    fn __repr__(&self) -> String {
        format!("Rational({}, {})", self.num, self.den)
    }

    fn __str__(&self) -> String {
        format!("{}/{}", self.num, self.den)
    }
}

impl From<RffRational> for Rational {
    fn from(value: RffRational) -> Self {
        Self {
            num: value.num,
            den: value.den,
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct MediaType {
    pub(crate) inner: RffMediaType,
}

#[pymethods]
impl MediaType {
    #[new]
    fn new(name: &str) -> PyResult<Self> {
        Self::parse(name)
    }

    #[getter]
    fn name(&self) -> String {
        self.inner.to_string()
    }

    fn __repr__(&self) -> String {
        format!("MediaType({:?})", self.inner.to_string())
    }

    fn __str__(&self) -> String {
        self.inner.to_string()
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn VIDEO() -> MediaType {
        MediaType {
            inner: RffMediaType::Video,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn AUDIO() -> MediaType {
        MediaType {
            inner: RffMediaType::Audio,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn SUBTITLE() -> MediaType {
        MediaType {
            inner: RffMediaType::Subtitle,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn DATA() -> MediaType {
        MediaType {
            inner: RffMediaType::Data,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn ATTACHMENT() -> MediaType {
        MediaType {
            inner: RffMediaType::Attachment,
        }
    }
}

impl From<RffMediaType> for MediaType {
    fn from(value: RffMediaType) -> Self {
        Self { inner: value }
    }
}

impl SampleFormat {
    pub(crate) fn parse(name: &str) -> Option<Self> {
        let name = name.trim().to_ascii_lowercase();
        let name = name.strip_suffix("le").unwrap_or(&name);
        let inner = match name {
            "u8" | "pcm_u8" => RffSampleFormat::U8,
            "s16" | "pcm_s16" => RffSampleFormat::S16,
            "s24" | "pcm_s24" => RffSampleFormat::S24,
            "s32" | "pcm_s32" => RffSampleFormat::S32,
            "f32" | "flt" | "pcm_f32" => RffSampleFormat::F32,
            "f64" | "dbl" | "pcm_f64" => RffSampleFormat::F64,
            "f32planar" | "fltp" => RffSampleFormat::F32Planar,
            _ => return None,
        };
        Some(Self { inner })
    }
}

impl MediaType {
    pub(crate) fn parse(name: &str) -> PyResult<Self> {
        match name.trim().to_ascii_lowercase().as_str() {
            "video" | "v" => Ok(Self {
                inner: RffMediaType::Video,
            }),
            "audio" | "a" => Ok(Self {
                inner: RffMediaType::Audio,
            }),
            "subtitle" | "s" => Ok(Self {
                inner: RffMediaType::Subtitle,
            }),
            "data" | "d" => Ok(Self {
                inner: RffMediaType::Data,
            }),
            "attachment" | "t" => Ok(Self {
                inner: RffMediaType::Attachment,
            }),
            other => Err(errors::invalid_option(format!(
                "unknown media type `{other}`"
            ))),
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct CodecId {
    pub(crate) inner: RffCodecId,
}

#[pymethods]
impl CodecId {
    #[new]
    fn new(name: &str) -> PyResult<Self> {
        RffCodecId::from_name(name)
            .map(|inner| Self { inner })
            .ok_or_else(|| errors::InvalidOptionError::new_err(format!("unknown codec `{name}`")))
    }

    #[staticmethod]
    fn from_name(name: &str) -> PyResult<Self> {
        Self::new(name)
    }

    #[getter]
    fn name(&self) -> String {
        self.inner.name().to_string()
    }

    #[getter]
    fn media_type(&self) -> MediaType {
        MediaType::from(self.inner.media_type())
    }

    fn __repr__(&self) -> String {
        format!("CodecId({:?})", self.inner.name())
    }

    fn __str__(&self) -> String {
        self.inner.name().to_string()
    }
}

impl From<RffCodecId> for CodecId {
    fn from(value: RffCodecId) -> Self {
        Self { inner: value }
    }
}

impl CodecId {
    pub(crate) fn name_str(&self) -> &'static str {
        self.inner.name()
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug)]
pub struct PixelFormat {
    pub(crate) inner: RffPixelFormat,
}

#[pymethods]
impl PixelFormat {
    #[new]
    fn new(name: &str) -> PyResult<Self> {
        RffPixelFormat::from_name(name)
            .map(|inner| Self { inner })
            .ok_or_else(|| {
                errors::InvalidOptionError::new_err(format!("unknown pixel format `{name}`"))
            })
    }

    #[staticmethod]
    fn from_name(name: &str) -> PyResult<Self> {
        Self::new(name)
    }

    #[getter]
    fn name(&self) -> String {
        self.inner.name().to_string()
    }

    #[getter]
    fn is_rgb(&self) -> bool {
        self.inner.is_rgb()
    }

    #[getter]
    fn has_alpha(&self) -> bool {
        self.inner.has_alpha()
    }

    #[getter]
    fn bit_depth(&self) -> u32 {
        self.inner.bit_depth()
    }

    #[getter]
    fn bytes_per_sample(&self) -> usize {
        self.inner.bytes_per_sample()
    }

    fn __repr__(&self) -> String {
        format!("PixelFormat({:?})", self.inner.name())
    }

    fn __str__(&self) -> String {
        self.inner.name().to_string()
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug)]
pub struct SampleFormat {
    pub(crate) inner: RffSampleFormat,
}

#[pymethods]
impl SampleFormat {
    #[new]
    fn new(name: &str) -> PyResult<Self> {
        Self::parse(name)
            .ok_or_else(|| errors::invalid_option(format!("unknown sample format `{name}`")))
    }

    #[staticmethod]
    fn from_name(name: &str) -> PyResult<Self> {
        Self::new(name)
    }

    #[getter]
    fn name(&self) -> String {
        self.inner.name().to_string()
    }

    #[getter]
    fn bytes_per_sample(&self) -> usize {
        self.inner.bytes_per_sample()
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn S16() -> SampleFormat {
        SampleFormat {
            inner: RffSampleFormat::S16,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn F32() -> SampleFormat {
        SampleFormat {
            inner: RffSampleFormat::F32,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn F32PLANAR() -> SampleFormat {
        SampleFormat {
            inner: RffSampleFormat::F32Planar,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn U8() -> SampleFormat {
        SampleFormat {
            inner: RffSampleFormat::U8,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn S24() -> SampleFormat {
        SampleFormat {
            inner: RffSampleFormat::S24,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn S32() -> SampleFormat {
        SampleFormat {
            inner: RffSampleFormat::S32,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn F64() -> SampleFormat {
        SampleFormat {
            inner: RffSampleFormat::F64,
        }
    }

    fn __repr__(&self) -> String {
        format!("SampleFormat({:?})", self.inner.name())
    }

    fn __str__(&self) -> String {
        self.inner.name().to_string()
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug)]
pub struct ColorRange {
    pub(crate) inner: RffColorRange,
}

#[pymethods]
impl ColorRange {
    #[new]
    fn new(name: &str) -> PyResult<Self> {
        match name {
            "unspecified" => Ok(Self {
                inner: RffColorRange::Unspecified,
            }),
            "limited" => Ok(Self {
                inner: RffColorRange::Limited,
            }),
            "full" => Ok(Self {
                inner: RffColorRange::Full,
            }),
            other => Err(errors::InvalidOptionError::new_err(format!(
                "unknown color range `{other}`"
            ))),
        }
    }

    #[getter]
    fn name(&self) -> String {
        format!("{:?}", self.inner).to_lowercase()
    }

    fn __repr__(&self) -> String {
        format!("ColorRange({:?})", self.name())
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn UNSPECIFIED() -> ColorRange {
        ColorRange {
            inner: RffColorRange::Unspecified,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn LIMITED() -> ColorRange {
        ColorRange {
            inner: RffColorRange::Limited,
        }
    }

    #[classattr]
    #[allow(non_snake_case)]
    fn FULL() -> ColorRange {
        ColorRange {
            inner: RffColorRange::Full,
        }
    }
}

impl From<RffColorRange> for ColorRange {
    fn from(value: RffColorRange) -> Self {
        Self { inner: value }
    }
}

#[pyclass(module = "remade_ffmpeg")]
#[derive(Clone, Default, Debug)]
pub struct Dictionary {
    pub(crate) inner: rff::core::Dictionary,
}

#[pymethods]
impl Dictionary {
    #[new]
    #[pyo3(signature = (items=None))]
    fn new(items: Option<&Bound<'_, PyDict>>) -> PyResult<Self> {
        let mut dictionary = rff::core::Dictionary::new();
        if let Some(items) = items {
            for (key, value) in items.iter() {
                dictionary.set(key.extract::<String>()?, value.extract::<String>()?);
            }
        }
        Ok(Self { inner: dictionary })
    }

    fn set(&mut self, key: String, value: String) {
        self.inner.set(key, value);
    }

    fn get(&self, key: &str) -> Option<String> {
        self.inner.get(key).map(str::to_string)
    }

    fn get_int(&self, key: &str) -> Option<i64> {
        self.inner.get_int(key)
    }

    fn get_bitrate(&self, key: &str) -> Option<i64> {
        self.inner.get_bitrate(key)
    }

    fn items(&self) -> Vec<(String, String)> {
        self.inner
            .iter()
            .map(|(key, value)| (key.to_string(), value.to_string()))
            .collect()
    }

    fn is_empty(&self) -> bool {
        self.inner.is_empty()
    }

    fn __len__(&self) -> usize {
        self.inner.len()
    }

    fn __contains__(&self, key: &str) -> bool {
        self.inner.get(key).is_some()
    }

    fn __repr__(&self) -> String {
        format!("Dictionary({:?})", self.items())
    }
}

impl Dictionary {
    pub(crate) fn from_engine(inner: rff::core::Dictionary) -> Self {
        Self { inner }
    }

    pub(crate) fn to_engine(&self) -> rff::core::Dictionary {
        self.inner.clone()
    }

    pub(crate) fn set_pair(&mut self, key: impl Into<String>, value: impl Into<String>) {
        self.inner.set(key, value);
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct MuxCaps {
    codecs: Vec<CodecId>,
    max_streams: Option<usize>,
    still_image: bool,
}

#[pymethods]
impl MuxCaps {
    #[getter]
    fn codecs(&self) -> Vec<CodecId> {
        self.codecs.clone()
    }

    #[getter]
    fn max_streams(&self) -> Option<usize> {
        self.max_streams
    }

    #[getter]
    fn still_image(&self) -> bool {
        self.still_image
    }

    fn accepts(&self, codec: PyRef<'_, CodecId>) -> bool {
        self.codecs.iter().any(|item| item.inner == codec.inner)
    }

    fn accepts_media(&self, media_type: PyRef<'_, MediaType>) -> bool {
        self.codecs
            .iter()
            .any(|item| item.media_type().inner == media_type.inner)
    }

    fn codecs_for(&self, media_type: PyRef<'_, MediaType>) -> Vec<CodecId> {
        self.codecs
            .iter()
            .filter(|item| item.media_type().inner == media_type.inner)
            .copied()
            .collect()
    }

    fn __repr__(&self) -> String {
        format!(
            "MuxCaps(codecs={:?}, max_streams={:?}, still_image={})",
            self.codecs
                .iter()
                .map(|c| c.inner.name())
                .collect::<Vec<_>>(),
            self.max_streams,
            self.still_image
        )
    }
}

impl From<&RffMuxCaps> for MuxCaps {
    fn from(value: &RffMuxCaps) -> Self {
        Self {
            codecs: value.codecs.iter().map(|c| CodecId::from(*c)).collect(),
            max_streams: value.max_streams,
            still_image: value.still_image,
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct CodecInfo {
    id: CodecId,
    name: String,
    long_name: String,
    media_type: MediaType,
    can_decode: bool,
    can_encode: bool,
}

#[pymethods]
impl CodecInfo {
    #[getter]
    fn id(&self) -> CodecId {
        self.id
    }

    #[getter]
    fn name(&self) -> String {
        self.name.clone()
    }

    #[getter]
    fn long_name(&self) -> String {
        self.long_name.clone()
    }

    #[getter]
    fn media_type(&self) -> MediaType {
        self.media_type
    }

    #[getter]
    fn can_decode(&self) -> bool {
        self.can_decode
    }

    #[getter]
    fn can_encode(&self) -> bool {
        self.can_encode
    }

    fn __repr__(&self) -> String {
        format!(
            "CodecInfo(name={:?}, media_type={:?}, decode={}, encode={})",
            self.name,
            self.media_type.name(),
            self.can_decode,
            self.can_encode
        )
    }
}

impl From<&RffCodec> for CodecInfo {
    fn from(value: &RffCodec) -> Self {
        Self {
            id: CodecId::from(value.id),
            name: value.name.to_string(),
            long_name: value.long_name.to_string(),
            media_type: MediaType::from(value.media_type),
            can_decode: value.decoder.is_some(),
            can_encode: value.encoder.is_some(),
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct FormatInfo {
    name: String,
    long_name: String,
    extensions: Vec<String>,
    can_demux: bool,
    can_mux: bool,
    has_path_muxer: bool,
    has_probe: bool,
    mux_caps: MuxCaps,
}

#[pymethods]
impl FormatInfo {
    #[getter]
    fn name(&self) -> String {
        self.name.clone()
    }

    #[getter]
    fn long_name(&self) -> String {
        self.long_name.clone()
    }

    #[getter]
    fn extensions(&self) -> Vec<String> {
        self.extensions.clone()
    }

    #[getter]
    fn can_demux(&self) -> bool {
        self.can_demux
    }

    #[getter]
    fn can_mux(&self) -> bool {
        self.can_mux
    }

    #[getter]
    fn has_path_muxer(&self) -> bool {
        self.has_path_muxer
    }

    #[getter]
    fn has_probe(&self) -> bool {
        self.has_probe
    }

    #[getter]
    fn mux_caps(&self) -> MuxCaps {
        self.mux_caps.clone()
    }

    fn __repr__(&self) -> String {
        format!(
            "FormatInfo(name={:?}, extensions={:?}, read={}, write={})",
            self.name, self.extensions, self.can_demux, self.can_mux
        )
    }
}

impl From<&RffFormat> for FormatInfo {
    fn from(value: &RffFormat) -> Self {
        Self {
            name: value.name.to_string(),
            long_name: value.long_name.to_string(),
            extensions: value.extensions.iter().map(|s| s.to_string()).collect(),
            can_demux: value.can_demux(),
            can_mux: value.can_mux(),
            has_path_muxer: value.muxer_path.is_some(),
            has_probe: value.probe.is_some(),
            mux_caps: MuxCaps::from(&value.mux_caps),
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct StreamInfo {
    index: usize,
    media_type: MediaType,
    codec_id: CodecId,
    time_base: Rational,
    width: u32,
    height: u32,
    sample_rate: u32,
    channels: u16,
}

#[pymethods]
impl StreamInfo {
    #[getter]
    fn index(&self) -> usize {
        self.index
    }

    #[getter]
    fn media_type(&self) -> MediaType {
        self.media_type
    }

    #[getter]
    fn codec_id(&self) -> CodecId {
        self.codec_id
    }

    #[getter]
    fn time_base(&self) -> Rational {
        self.time_base
    }

    #[getter]
    fn width(&self) -> u32 {
        self.width
    }

    #[getter]
    fn height(&self) -> u32 {
        self.height
    }

    #[getter]
    fn sample_rate(&self) -> u32 {
        self.sample_rate
    }

    #[getter]
    fn channels(&self) -> u16 {
        self.channels
    }

    fn __repr__(&self) -> String {
        format!(
            "StreamInfo(index={}, type={:?}, codec={:?})",
            self.index,
            self.media_type.name(),
            self.codec_id.name()
        )
    }
}

impl From<&rff::probe::StreamInfo> for StreamInfo {
    fn from(value: &rff::probe::StreamInfo) -> Self {
        Self {
            index: value.index,
            media_type: MediaType::from(value.media_type),
            codec_id: CodecId::from(value.codec_id),
            time_base: Rational::from(value.time_base),
            width: value.width,
            height: value.height,
            sample_rate: value.sample_rate,
            channels: value.channels,
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct MediaInfo {
    format_name: String,
    streams: Vec<StreamInfo>,
}

#[pymethods]
impl MediaInfo {
    #[getter]
    fn format_name(&self) -> String {
        self.format_name.clone()
    }

    #[getter]
    fn streams(&self) -> Vec<StreamInfo> {
        self.streams.clone()
    }

    fn __repr__(&self) -> String {
        format!(
            "MediaInfo(format_name={:?}, streams={})",
            self.format_name,
            self.streams.len()
        )
    }
}

impl From<&rff::probe::MediaInfo> for MediaInfo {
    fn from(value: &rff::probe::MediaInfo) -> Self {
        Self {
            format_name: value.format_name.clone(),
            streams: value.streams.iter().map(StreamInfo::from).collect(),
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct Chapter {
    id: u64,
    time_base: Rational,
    start: i64,
    end: i64,
    title: Option<String>,
    metadata: Dictionary,
}

#[pymethods]
impl Chapter {
    #[getter]
    fn id(&self) -> u64 {
        self.id
    }

    #[getter]
    fn time_base(&self) -> Rational {
        self.time_base
    }

    #[getter]
    fn start(&self) -> i64 {
        self.start
    }

    #[getter]
    fn end(&self) -> i64 {
        self.end
    }

    #[getter]
    fn title(&self) -> Option<String> {
        self.title.clone()
    }

    #[getter]
    fn metadata(&self) -> Dictionary {
        self.metadata.clone()
    }

    fn start_in(&self, scale: u32) -> i64 {
        self.as_engine().start_in(scale)
    }

    fn end_in(&self, scale: u32) -> i64 {
        self.as_engine().end_in(scale)
    }

    fn __repr__(&self) -> String {
        format!(
            "Chapter(id={}, title={:?}, start={}, end={})",
            self.id, self.title, self.start, self.end
        )
    }
}

impl Chapter {
    fn as_engine(&self) -> RffChapter {
        RffChapter::new(
            self.id,
            RffRational::new(self.time_base.num, self.time_base.den),
            self.start,
            self.end,
        )
    }
}

impl From<&RffChapter> for Chapter {
    fn from(value: &RffChapter) -> Self {
        Self {
            id: value.id,
            time_base: Rational::from(value.time_base),
            start: value.start,
            end: value.end,
            title: value.title().map(str::to_string),
            metadata: Dictionary::from_engine(value.metadata.clone()),
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug)]
pub struct ColorInfo {
    #[pyo3(get)]
    pub primaries: u16,
    #[pyo3(get)]
    pub transfer: u16,
    #[pyo3(get)]
    pub matrix: u16,
}

impl From<RffColorInfo> for ColorInfo {
    fn from(value: RffColorInfo) -> Self {
        Self {
            primaries: value.primaries,
            transfer: value.transfer,
            matrix: value.matrix,
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug)]
pub struct MasteringDisplay {
    #[pyo3(get)]
    pub red: (u16, u16),
    #[pyo3(get)]
    pub green: (u16, u16),
    #[pyo3(get)]
    pub blue: (u16, u16),
    #[pyo3(get)]
    pub white_point: (u16, u16),
    #[pyo3(get)]
    pub max_luminance: u32,
    #[pyo3(get)]
    pub min_luminance: u32,
}

impl From<rff::core::MasteringDisplay> for MasteringDisplay {
    fn from(value: rff::core::MasteringDisplay) -> Self {
        Self {
            red: value.red,
            green: value.green,
            blue: value.blue,
            white_point: value.white_point,
            max_luminance: value.max_luminance,
            min_luminance: value.min_luminance,
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug)]
pub struct ContentLightLevel {
    #[pyo3(get)]
    pub max_cll: u16,
    #[pyo3(get)]
    pub max_fall: u16,
}

impl From<RffContentLightLevel> for ContentLightLevel {
    fn from(value: RffContentLightLevel) -> Self {
        Self {
            max_cll: value.max_cll,
            max_fall: value.max_fall,
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug)]
pub struct CleanAperture {
    #[pyo3(get)]
    pub width: (u32, u32),
    #[pyo3(get)]
    pub height: (u32, u32),
    #[pyo3(get)]
    pub horiz_offset: (i32, u32),
    #[pyo3(get)]
    pub vert_offset: (i32, u32),
}

impl From<rff::core::CleanAperture> for CleanAperture {
    fn from(value: rff::core::CleanAperture) -> Self {
        Self {
            width: value.width,
            height: value.height,
            horiz_offset: value.horiz_offset,
            vert_offset: value.vert_offset,
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct Timecode {
    #[pyo3(get)]
    pub start_frame: u32,
    #[pyo3(get)]
    pub frames_per_second: u8,
    #[pyo3(get)]
    pub drop_frame: bool,
    #[pyo3(get)]
    pub timescale: u32,
    #[pyo3(get)]
    pub frame_duration: u32,
    #[pyo3(get)]
    pub flags: u32,
    #[pyo3(get)]
    pub reel_name: Option<String>,
}

#[pymethods]
impl Timecode {
    fn components(&self) -> (u32, u32, u32, u32) {
        rff::core::Timecode {
            start_frame: self.start_frame,
            frames_per_second: self.frames_per_second,
            drop_frame: self.drop_frame,
            timescale: self.timescale,
            frame_duration: self.frame_duration,
            flags: self.flags,
            reel_name: self.reel_name.clone(),
        }
        .components()
    }

    fn __str__(&self) -> String {
        let (h, m, s, f) = self.components();
        let separator = if self.drop_frame { ';' } else { ':' };
        format!("{h:02}:{m:02}:{s:02}{separator}{f:02}")
    }
}

impl From<&rff::core::Timecode> for Timecode {
    fn from(value: &rff::core::Timecode) -> Self {
        Self {
            start_frame: value.start_frame,
            frames_per_second: value.frames_per_second,
            drop_frame: value.drop_frame,
            timescale: value.timescale,
            frame_duration: value.frame_duration,
            flags: value.flags,
            reel_name: value.reel_name.clone(),
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug, Default)]
pub struct Disposition {
    #[pyo3(get)]
    pub default: Option<bool>,
    #[pyo3(get)]
    pub enabled: Option<bool>,
    #[pyo3(get)]
    pub forced: bool,
    #[pyo3(get)]
    pub hearing_impaired: bool,
    #[pyo3(get)]
    pub visual_impaired: bool,
    #[pyo3(get)]
    pub original: bool,
    #[pyo3(get)]
    pub commentary: bool,
}

impl From<RffDisposition> for Disposition {
    fn from(value: RffDisposition) -> Self {
        Self {
            default: value.default,
            enabled: value.enabled,
            forced: value.forced,
            hearing_impaired: value.hearing_impaired,
            visual_impaired: value.visual_impaired,
            original: value.original,
            commentary: value.commentary,
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct Stream {
    index: usize,
    codec_id: CodecId,
    media_type: MediaType,
    time_base: Rational,
    width: u32,
    height: u32,
    pixel_format: Option<String>,
    color_range: String,
    sample_rate: u32,
    channels: u16,
    sample_format: Option<String>,
    extradata: Vec<u8>,
    duration: Option<i64>,
    nb_frames: Option<u64>,
    codec_tag: Option<[u8; 4]>,
    color: ColorInfo,
    mastering_display: Option<MasteringDisplay>,
    content_light: Option<ContentLightLevel>,
    pixel_aspect: Option<(u32, u32)>,
    clean_aperture: Option<CleanAperture>,
    timecode: Option<Timecode>,
    alpha_mode: bool,
    codec_delay_ns: u64,
    seek_preroll_ns: u64,
    display_matrix: Option<[i32; 9]>,
    language: Option<String>,
    name: Option<String>,
    disposition: Disposition,
    field_order: Option<u8>,
    stereo_mode: Option<u8>,
    codec_string: Option<String>,
}

#[pymethods]
impl Stream {
    #[getter]
    fn index(&self) -> usize {
        self.index
    }

    #[getter]
    fn codec_id(&self) -> CodecId {
        self.codec_id
    }

    #[getter]
    fn media_type(&self) -> MediaType {
        self.media_type
    }

    #[getter]
    fn time_base(&self) -> Rational {
        self.time_base
    }

    #[getter]
    fn width(&self) -> u32 {
        self.width
    }

    #[getter]
    fn height(&self) -> u32 {
        self.height
    }

    #[getter]
    fn pixel_format(&self) -> Option<String> {
        self.pixel_format.clone()
    }

    #[getter]
    fn color_range(&self) -> String {
        self.color_range.clone()
    }

    #[getter]
    fn sample_rate(&self) -> u32 {
        self.sample_rate
    }

    #[getter]
    fn channels(&self) -> u16 {
        self.channels
    }

    #[getter]
    fn sample_format(&self) -> Option<String> {
        self.sample_format.clone()
    }

    #[getter]
    fn extradata(&self) -> Vec<u8> {
        self.extradata.clone()
    }

    #[getter]
    fn duration(&self) -> Option<i64> {
        self.duration
    }

    #[getter]
    fn nb_frames(&self) -> Option<u64> {
        self.nb_frames
    }

    #[getter]
    fn codec_tag(&self) -> Option<String> {
        self.codec_tag
            .map(|tag| String::from_utf8_lossy(&tag).into_owned())
    }

    #[getter]
    fn codec_tag_bytes(&self) -> Option<Vec<u8>> {
        self.codec_tag.map(|tag| tag.to_vec())
    }

    #[getter]
    fn color(&self) -> ColorInfo {
        self.color
    }

    #[getter]
    fn mastering_display(&self) -> Option<MasteringDisplay> {
        self.mastering_display
    }

    #[getter]
    fn content_light(&self) -> Option<ContentLightLevel> {
        self.content_light
    }

    #[getter]
    fn pixel_aspect(&self) -> Option<(u32, u32)> {
        self.pixel_aspect
    }

    #[getter]
    fn clean_aperture(&self) -> Option<CleanAperture> {
        self.clean_aperture
    }

    #[getter]
    fn timecode(&self) -> Option<Timecode> {
        self.timecode.clone()
    }

    #[getter]
    fn alpha_mode(&self) -> bool {
        self.alpha_mode
    }

    #[getter]
    fn codec_delay_ns(&self) -> u64 {
        self.codec_delay_ns
    }

    #[getter]
    fn seek_preroll_ns(&self) -> u64 {
        self.seek_preroll_ns
    }

    #[getter]
    fn display_matrix(&self) -> Option<Vec<i32>> {
        self.display_matrix.map(|matrix| matrix.to_vec())
    }

    /// Clockwise display rotation in degrees, or None for a non-rotation
    /// matrix (flip, scale, shear).
    #[getter]
    fn rotation(&self) -> Option<f64> {
        match &self.display_matrix {
            None => Some(0.0),
            Some(matrix) => rff::format::matrix_rotation(matrix),
        }
    }

    #[getter]
    fn language(&self) -> Option<String> {
        self.language.clone()
    }

    #[getter]
    fn name(&self) -> Option<String> {
        self.name.clone()
    }

    #[getter]
    fn disposition(&self) -> Disposition {
        self.disposition
    }

    #[getter]
    fn field_order(&self) -> Option<u8> {
        self.field_order
    }

    #[getter]
    fn stereo_mode(&self) -> Option<u8> {
        self.stereo_mode
    }

    #[getter]
    fn codec_string(&self) -> Option<String> {
        self.codec_string.clone()
    }

    fn __repr__(&self) -> String {
        format!(
            "Stream(index={}, type={:?}, codec={:?}, width={}, height={})",
            self.index,
            self.media_type.name(),
            self.codec_id.name(),
            self.width,
            self.height
        )
    }
}

impl From<&RffStream> for Stream {
    fn from(value: &RffStream) -> Self {
        Self {
            index: value.index,
            codec_id: CodecId::from(value.codec_id),
            media_type: MediaType::from(value.media_type),
            time_base: Rational::from(value.time_base),
            width: value.width,
            height: value.height,
            pixel_format: value.pixel_format.map(|p| p.name().to_string()),
            color_range: format!("{:?}", value.color_range).to_lowercase(),
            sample_rate: value.sample_rate,
            channels: value.channels,
            sample_format: value.sample_format.map(|s| s.name().to_string()),
            extradata: value.extradata.clone(),
            duration: value.duration,
            nb_frames: value.nb_frames,
            codec_tag: value.codec_tag,
            color: ColorInfo::from(value.color),
            mastering_display: value.mastering_display.map(MasteringDisplay::from),
            content_light: value.content_light.map(ContentLightLevel::from),
            pixel_aspect: value.pixel_aspect,
            clean_aperture: value.clean_aperture.map(CleanAperture::from),
            timecode: value.timecode.as_ref().map(Timecode::from),
            alpha_mode: value.alpha_mode,
            codec_delay_ns: value.codec_delay_ns,
            seek_preroll_ns: value.seek_preroll_ns,
            display_matrix: value.display_matrix,
            language: value.language.clone(),
            name: value.name.clone(),
            disposition: Disposition::from(value.disposition),
            field_order: value.field_order,
            stereo_mode: value.stereo_mode,
            codec_string: value.codec_string.clone(),
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Copy, Debug)]
pub struct SourceStream {
    pub(crate) index: usize,
    pub(crate) media_type: MediaType,
    pub(crate) codec_id: CodecId,
}

#[pymethods]
impl SourceStream {
    #[new]
    fn new(index: usize, media_type: PyRef<'_, MediaType>, codec_id: PyRef<'_, CodecId>) -> Self {
        Self {
            index,
            media_type: *media_type,
            codec_id: *codec_id,
        }
    }

    #[getter]
    fn index(&self) -> usize {
        self.index
    }

    #[getter]
    fn media_type(&self) -> MediaType {
        self.media_type
    }

    #[getter]
    fn codec_id(&self) -> CodecId {
        self.codec_id
    }

    fn __repr__(&self) -> String {
        format!(
            "SourceStream(index={}, type={:?}, codec={:?})",
            self.index,
            self.media_type.name(),
            self.codec_id.name()
        )
    }
}

impl From<&rff::targets::SourceStream> for SourceStream {
    fn from(value: &rff::targets::SourceStream) -> Self {
        Self {
            index: value.index,
            media_type: MediaType::from(value.media_type),
            codec_id: CodecId::from(value.codec_id),
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct StreamPlan {
    input_index: usize,
    media_type: MediaType,
    from: CodecId,
    action: String,
    to: Option<CodecId>,
    lossy: bool,
    reason: Option<String>,
    detail: Option<String>,
}

#[pymethods]
impl StreamPlan {
    #[getter]
    fn input_index(&self) -> usize {
        self.input_index
    }

    #[getter]
    fn media_type(&self) -> MediaType {
        self.media_type
    }

    /// The source codec. Named `source_codec` because `from` is a Python keyword.
    #[getter]
    fn source_codec(&self) -> CodecId {
        self.from
    }

    #[getter]
    fn action(&self) -> String {
        self.action.clone()
    }

    #[getter]
    fn to(&self) -> Option<CodecId> {
        self.to
    }

    #[getter]
    fn lossy(&self) -> bool {
        self.lossy
    }

    #[getter]
    fn reason(&self) -> Option<String> {
        self.reason.clone()
    }

    #[getter]
    fn detail(&self) -> Option<String> {
        self.detail.clone()
    }

    fn __repr__(&self) -> String {
        format!(
            "StreamPlan(index={}, type={:?}, from={:?}, action={:?})",
            self.input_index,
            self.media_type.name(),
            self.from.name(),
            self.action
        )
    }
}

impl From<&rff::targets::StreamPlan> for StreamPlan {
    fn from(value: &rff::targets::StreamPlan) -> Self {
        let (action, to, lossy, reason, detail) = match value.action {
            rff::targets::Action::Copy => ("copy".to_string(), None, false, None, None),
            rff::targets::Action::Transcode { to, lossy } => (
                "transcode".to_string(),
                Some(CodecId::from(to)),
                lossy,
                None,
                None,
            ),
            rff::targets::Action::Drop(reason) => (
                "drop".to_string(),
                None,
                false,
                Some(reason.name().to_string()),
                Some(reason.to_string()),
            ),
        };
        Self {
            input_index: value.input_index,
            media_type: MediaType::from(value.media_type),
            from: CodecId::from(value.from),
            action,
            to,
            lossy,
            reason,
            detail,
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct Target {
    format: String,
    long_name: String,
    extension: String,
    extensions: Vec<String>,
    kind: String,
    fidelity: String,
    summary: String,
    args: Vec<String>,
    notes: Vec<String>,
    streams: Vec<StreamPlan>,
}

#[pymethods]
impl Target {
    #[getter]
    fn format(&self) -> String {
        self.format.clone()
    }

    #[getter]
    fn long_name(&self) -> String {
        self.long_name.clone()
    }

    #[getter]
    fn extension(&self) -> String {
        self.extension.clone()
    }

    #[getter]
    fn extensions(&self) -> Vec<String> {
        self.extensions.clone()
    }

    #[getter]
    fn kind(&self) -> String {
        self.kind.clone()
    }

    #[getter]
    fn fidelity(&self) -> String {
        self.fidelity.clone()
    }

    #[getter]
    fn summary(&self) -> String {
        self.summary.clone()
    }

    #[getter]
    fn args(&self) -> Vec<String> {
        self.args.clone()
    }

    #[getter]
    fn notes(&self) -> Vec<String> {
        self.notes.clone()
    }

    #[getter]
    fn streams(&self) -> Vec<StreamPlan> {
        self.streams.clone()
    }

    fn kept(&self) -> Vec<StreamPlan> {
        self.streams
            .iter()
            .filter(|stream| stream.action != "drop")
            .cloned()
            .collect()
    }

    fn dropped(&self) -> Vec<StreamPlan> {
        self.streams
            .iter()
            .filter(|stream| stream.action == "drop")
            .cloned()
            .collect()
    }

    fn stream_summary(&self) -> String {
        let mut parts: Vec<String> = self
            .streams
            .iter()
            .filter(|stream| stream.action != "drop")
            .map(StreamPlan::summary)
            .collect();
        if parts.is_empty() {
            parts.push("nothing".into());
        }
        let mut summary = parts.join(" + ");
        let dropped = self
            .streams
            .iter()
            .filter(|stream| stream.action == "drop")
            .count();
        if dropped > 0 {
            summary.push_str(&format!(", {dropped} dropped"));
        }
        summary
    }

    /// The equivalent command line, given concrete paths.
    fn command(&self, input: &str, output_stem: &str) -> String {
        let mut command = format!("rff -i {input}");
        for argument in &self.args {
            command.push(' ');
            command.push_str(argument);
        }
        format!("{command} {output_stem}.{}", self.extension)
    }

    fn __repr__(&self) -> String {
        format!(
            "Target(format={:?}, kind={:?}, fidelity={:?})",
            self.format, self.kind, self.fidelity
        )
    }
}

impl StreamPlan {
    fn summary(&self) -> String {
        match self.action.as_str() {
            "copy" => format!("{} copy", self.from.name()),
            "transcode" => match self.to {
                Some(to) => format!("{}->{}", self.from.name(), to.name()),
                None => format!("{} transcode", self.from.name()),
            },
            _ => match &self.detail {
                Some(detail) => format!("{} dropped ({detail})", self.from.name()),
                None => format!("{} dropped", self.from.name()),
            },
        }
    }
}

impl From<&rff::targets::Target> for Target {
    fn from(value: &rff::targets::Target) -> Self {
        Self {
            format: value.format.to_string(),
            long_name: value.long_name.to_string(),
            extension: value.extension.to_string(),
            extensions: value.extensions.iter().map(|s| s.to_string()).collect(),
            kind: value.kind.name().to_string(),
            fidelity: value.fidelity.name().to_string(),
            summary: value.summary(),
            args: value.args.clone(),
            notes: value.notes.clone(),
            streams: value.streams.iter().map(StreamPlan::from).collect(),
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct Plan {
    source_format: Option<String>,
    source: Vec<SourceStream>,
    targets: Vec<Target>,
}

#[pymethods]
impl Plan {
    #[getter]
    fn source_format(&self) -> Option<String> {
        self.source_format.clone()
    }

    #[getter]
    fn source(&self) -> Vec<SourceStream> {
        self.source.clone()
    }

    #[getter]
    fn targets(&self) -> Vec<Target> {
        self.targets.clone()
    }

    fn stream_copies(&self) -> Vec<Target> {
        self.targets
            .iter()
            .filter(|target| target.fidelity == "copy")
            .cloned()
            .collect()
    }

    fn of_kind(&self, kind: &str) -> Vec<Target> {
        self.targets
            .iter()
            .filter(|target| target.kind == kind)
            .cloned()
            .collect()
    }

    fn target(&self, format: &str) -> Option<Target> {
        self.targets
            .iter()
            .find(|target| target.format == format)
            .cloned()
    }

    fn __len__(&self) -> usize {
        self.targets.len()
    }

    fn __repr__(&self) -> String {
        format!(
            "Plan(source_format={:?}, targets={})",
            self.source_format,
            self.targets.len()
        )
    }
}

impl From<&rff::targets::Plan> for Plan {
    fn from(value: &rff::targets::Plan) -> Self {
        Self {
            source_format: value.source_format.clone(),
            source: value.source.iter().map(SourceStream::from).collect(),
            targets: value.targets.iter().map(Target::from).collect(),
        }
    }
}

#[pyclass(module = "remade_ffmpeg", frozen)]
#[derive(Clone, Debug)]
pub struct FormatSupport {
    format: String,
    long_name: String,
    extensions: Vec<String>,
    can_read: bool,
    can_write: bool,
    video: Vec<CodecId>,
    audio: Vec<CodecId>,
    subtitle: Vec<CodecId>,
    still_image: bool,
    max_streams: Option<usize>,
}

#[pymethods]
impl FormatSupport {
    #[getter]
    fn format(&self) -> String {
        self.format.clone()
    }

    #[getter]
    fn long_name(&self) -> String {
        self.long_name.clone()
    }

    #[getter]
    fn extensions(&self) -> Vec<String> {
        self.extensions.clone()
    }

    #[getter]
    fn can_read(&self) -> bool {
        self.can_read
    }

    #[getter]
    fn can_write(&self) -> bool {
        self.can_write
    }

    #[getter]
    fn video(&self) -> Vec<CodecId> {
        self.video.clone()
    }

    #[getter]
    fn audio(&self) -> Vec<CodecId> {
        self.audio.clone()
    }

    #[getter]
    fn subtitle(&self) -> Vec<CodecId> {
        self.subtitle.clone()
    }

    #[getter]
    fn still_image(&self) -> bool {
        self.still_image
    }

    #[getter]
    fn max_streams(&self) -> Option<usize> {
        self.max_streams
    }

    fn __repr__(&self) -> String {
        format!(
            "FormatSupport(format={:?}, read={}, write={})",
            self.format, self.can_read, self.can_write
        )
    }
}

impl From<&rff::targets::FormatSupport> for FormatSupport {
    fn from(value: &rff::targets::FormatSupport) -> Self {
        Self {
            format: value.format.to_string(),
            long_name: value.long_name.to_string(),
            extensions: value.extensions.iter().map(|s| s.to_string()).collect(),
            can_read: value.can_read,
            can_write: value.can_write,
            video: value.video.iter().map(|c| CodecId::from(*c)).collect(),
            audio: value.audio.iter().map(|c| CodecId::from(*c)).collect(),
            subtitle: value.subtitle.iter().map(|c| CodecId::from(*c)).collect(),
            still_image: value.still_image,
            max_streams: value.max_streams,
        }
    }
}

pub fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<Rational>()?;
    m.add_class::<MediaType>()?;
    m.add_class::<CodecId>()?;
    m.add_class::<PixelFormat>()?;
    m.add_class::<SampleFormat>()?;
    m.add_class::<ColorRange>()?;
    m.add_class::<Dictionary>()?;
    m.add_class::<MuxCaps>()?;
    m.add_class::<CodecInfo>()?;
    m.add_class::<FormatInfo>()?;
    m.add_class::<StreamInfo>()?;
    m.add_class::<MediaInfo>()?;
    m.add_class::<Chapter>()?;
    m.add_class::<ColorInfo>()?;
    m.add_class::<MasteringDisplay>()?;
    m.add_class::<ContentLightLevel>()?;
    m.add_class::<CleanAperture>()?;
    m.add_class::<Timecode>()?;
    m.add_class::<Disposition>()?;
    m.add_class::<Stream>()?;
    m.add_class::<SourceStream>()?;
    m.add_class::<StreamPlan>()?;
    m.add_class::<Target>()?;
    m.add_class::<Plan>()?;
    m.add_class::<FormatSupport>()?;
    Ok(())
}
