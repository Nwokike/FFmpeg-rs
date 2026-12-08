use pyo3::create_exception;
use pyo3::exceptions::{PyException, PyOSError};
use pyo3::prelude::*;

create_exception!(remade_ffmpeg, RemadeFfmpegError, PyException);
create_exception!(remade_ffmpeg, InvalidDataError, RemadeFfmpegError);
create_exception!(remade_ffmpeg, UnsupportedError, RemadeFfmpegError);
create_exception!(remade_ffmpeg, CodecNotFoundError, RemadeFfmpegError);
create_exception!(remade_ffmpeg, FormatNotFoundError, RemadeFfmpegError);
create_exception!(remade_ffmpeg, InvalidOptionError, RemadeFfmpegError);
create_exception!(remade_ffmpeg, RemadeIOError, PyOSError);

pub fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    let py = m.py();
    m.add("RemadeFfmpegError", py.get_type::<RemadeFfmpegError>())?;
    m.add("InvalidDataError", py.get_type::<InvalidDataError>())?;
    m.add("UnsupportedError", py.get_type::<UnsupportedError>())?;
    m.add("CodecNotFoundError", py.get_type::<CodecNotFoundError>())?;
    m.add("FormatNotFoundError", py.get_type::<FormatNotFoundError>())?;
    m.add("InvalidOptionError", py.get_type::<InvalidOptionError>())?;
    m.add("RemadeIOError", py.get_type::<RemadeIOError>())?;
    Ok(())
}

pub fn invalid_option(message: impl Into<String>) -> PyErr {
    InvalidOptionError::new_err(message.into())
}

pub fn codec_not_found(message: impl Into<String>) -> PyErr {
    CodecNotFoundError::new_err(message.into())
}

pub fn format_not_found(message: impl Into<String>) -> PyErr {
    FormatNotFoundError::new_err(message.into())
}

pub fn remade_error(message: impl Into<String>) -> PyErr {
    RemadeFfmpegError::new_err(message.into())
}

pub fn to_py_err(error: rff::core::Error) -> PyErr {
    match error {
        rff::core::Error::Unimplemented(label) => {
            UnsupportedError::new_err(format!("not yet implemented: {label}"))
        }
        rff::core::Error::Eof => RemadeFfmpegError::new_err("end of stream"),
        rff::core::Error::Again => RemadeFfmpegError::new_err("more input required"),
        rff::core::Error::InvalidData(message) => InvalidDataError::new_err(message),
        rff::core::Error::Unsupported(message) => UnsupportedError::new_err(message),
        rff::core::Error::DecoderNotFound(codec) => {
            CodecNotFoundError::new_err(format!("no decoder for `{}`", codec.name()))
        }
        rff::core::Error::EncoderNotFound(codec) => {
            CodecNotFoundError::new_err(format!("no encoder for `{}`", codec.name()))
        }
        rff::core::Error::MuxerNotFound(format) => {
            FormatNotFoundError::new_err(format!("no muxer for `{format}`"))
        }
        rff::core::Error::DemuxerNotFound(path) => {
            FormatNotFoundError::new_err(format!("no demuxer for `{path}`"))
        }
        rff::core::Error::Option(message) => InvalidOptionError::new_err(message),
        rff::core::Error::Io(error) => RemadeIOError::new_err(error.to_string()),
        other => RemadeFfmpegError::new_err(other.to_string()),
    }
}
