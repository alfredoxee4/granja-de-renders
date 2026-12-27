import sys, os, time, subprocess, re, numpy as np, cv2, ncnn, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); ent, sal = sys.argv[1:]; os.makedirs(os.path.dirname(sal), exist_ok=True); D = os.path.dirname(os.path.abspath(__file__)) + '/mod/realesr-animevideov3-x2'
def red(sencilla=False):
    # Algunas maquinas dan valores rotos con los atajos de calculo: ahi se usa la red sin atajos.
    n = ncnn.Net(); n.opt.use_vulkan_compute = False; n.opt.num_threads = os.cpu_count()
    for o in ('use_fp16_arithmetic', 'use_fp16_packed', 'use_fp16_storage', 'use_bf16_storage'): setattr(n.opt, o, False)
    if sencilla:
        for o in ('use_winograd_convolution', 'use_sgemm_convolution'): setattr(n.opt, o, False)
    n.load_param(D + '.param'); n.load_model(D + '.bin'); return n
n = red(); fallos = 0
def losa(im):
    v = np.ascontiguousarray(im.transpose(2, 0, 1).astype(np.float32) / 255)   # v tiene que seguir viva hasta el final: ncnn lee su memoria sin copiarla
    m = ncnn.Mat(v).clone(); ex = n.create_extractor(); ex.input('data', m); _, o = ex.extract('output'); r = np.array(o).copy(); assert v.shape[0] == 3; return r
def pasa(im, T=270, p=14):
    global n, fallos
    h, w = im.shape[:2]; o = np.zeros((h * 2, w * 2, 3), np.uint8); q = cv2.copyMakeBorder(im, p, p, p, p, cv2.BORDER_REFLECT_101)
    for y in range(0, h, T):
        for x in range(0, w, T):
            a, b = min(T, h - y), min(T, w - x)
            for v in range(9):
                r = losa(q[y:y + a + 2 * p, x:x + b + 2 * p])[:, p * 2:(p + a) * 2, p * 2:(p + b) * 2]
                if np.isfinite(r).all(): break
                fallos += 1; print('valor roto', fallos, float(np.isfinite(r).mean()), flush=True)
                if v >= 2: n = red(True)
            assert np.isfinite(r).all(); o[y * 2:(y + a) * 2, x * 2:(x + b) * 2] = (r.transpose(1, 2, 0).clip(0, 1) * 255 + .5).astype(np.uint8)
    return o
w, h = map(int, re.search(r'Video:.*? (\d{3,4})x(\d{3,4})', subprocess.run([FF, '-i', ent], capture_output=True, text=True).stderr).groups())
A = subprocess.Popen([FF, '-v', 'error', '-i', ent, '-vf', 'scale=in_color_matrix=bt709:in_range=pc:out_range=pc,format=rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
B = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '60', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=pc,format=yuv444p', '-colorspace', 'bt709', '-color_range', 'pc', '-c:v', 'libx264', '-preset', 'fast', '-crf', '11', sal], stdin=subprocess.PIPE)
t = time.time(); k = 0; antes = None
while True:
    b = A.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    im = np.frombuffer(b, np.uint8).reshape(h, w, 3); u = pasa(im); base = cv2.resize(im, (w * 2, h * 2), interpolation=cv2.INTER_LANCZOS4)
    d = float(np.abs(u.astype(np.int16) - base).mean())
    if d > 14: u = pasa(im); d = float(np.abs(u.astype(np.int16) - base).mean())
    assert d < 14, (k, d)
    B.stdin.write(cv2.resize(cv2.addWeighted(u, .5, base, .5, 0), (w, h), interpolation=cv2.INTER_AREA).tobytes()); k += 1
B.stdin.close(); assert B.wait() == 0; print(ent, k, 'cuadros', round(time.time() - t), 's', os.path.getsize(sal))
