import samplebpparameters.parameters as p
import samplebpparameters.pipeline as pipeline
import tempfile


def test_can_process_torus():
    with tempfile.TemporaryDirectory() as tempdir:
        input_file_path = "dummy.file"
        pipeline.process(input_file_path, tempdir, p.JOB)
