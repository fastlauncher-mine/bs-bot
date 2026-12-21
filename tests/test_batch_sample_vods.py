from scripts.batch_sample_vods import find_video


def test_finds_authorized_local_vod(tmp_path):
    video = tmp_path / "wf26-d1.mp4"
    video.write_bytes(b"test")
    assert find_video(tmp_path, "wf26-d1") == video


def test_missing_video_returns_none(tmp_path):
    assert find_video(tmp_path, "not-downloaded") is None
