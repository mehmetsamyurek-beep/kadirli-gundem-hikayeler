import sys, subprocess, pathlib
from playwright.sync_api import sync_playwright
D = pathlib.Path(__file__).parent
mode = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width":1080,"height":1920})
    pg.goto((D/"index.html").as_uri()); pg.wait_for_timeout(800)
    if mode == "test":
        for t in [1.6,4.5,7.9,11.5,16.0,22.0]:
            pg.evaluate(f"render({t})"); pg.screenshot(path=str(D/f"test_{t}.jpg"), type="jpeg", quality=80)
    else:
        ff = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate","30","-c:v","mjpeg","-i","-",
            "-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-r","30",str(D/"video_tmp.mp4")], stdin=subprocess.PIPE)
        for i in range(780):
            pg.evaluate(f"render({i/30})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close(); ff.wait(); print("rc", ff.returncode)
    b.close()
