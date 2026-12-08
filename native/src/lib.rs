mod core_types;
mod engine;
mod errors;
mod filters;
mod remux;
mod spec;

use pyo3::prelude::*;

#[pymodule]
fn remade_ffmpeg(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add("__version__", env!("CARGO_PKG_VERSION"))?;
    m.add("RFF_VERSION", rff::VERSION)?;

    errors::register(m)?;
    core_types::register(m)?;
    filters::register(m)?;
    spec::register(m)?;
    engine::register(m)?;
    remux::register(m)?;
    Ok(())
}
