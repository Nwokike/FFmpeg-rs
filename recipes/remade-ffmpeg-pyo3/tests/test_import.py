def test_import() -> None:
    import remade_ffmpeg

    engine = remade_ffmpeg.Engine()
    assert remade_ffmpeg.RFF_VERSION == "0.9.9"
    assert engine.codecs()
    assert engine.formats()
    assert engine.format_matrix()
    assert engine.readable_extensions()
    assert remade_ffmpeg.FilterChain("scale=320:240").output_dims(640, 480) == (320, 240)
    assert remade_ffmpeg.Resampler(8_000, 16_000, 1).out_rate == 16_000
