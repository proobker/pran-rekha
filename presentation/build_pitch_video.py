"""Builds the 49 s pitch video (media/pitch-demo.mp4) from the existing demo footage.
Run from the repo root: python presentation/build_pitch_video.py .   (needs ffmpeg on PATH)"""
import subprocess, sys, pathlib, tempfile

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
MEDIA = ROOT / "presentation/media"
LOGO = ROOT / "apps/web/public/brand/pranrekha-logo.png"
OUT = MEDIA / "pitch-demo.mp4"
TMP = pathlib.Path(tempfile.gettempdir()) / "pran-rekha-pitch"
TMP.mkdir(exist_ok=True)

def ff(p):  # path escaped for ffmpeg filter args
    return str(p.resolve()).replace("\\", "/").replace(":", "\\:")

FONTS = ROOT / "presentation/fonts"
BOLD, MED, REG = (ff(FONTS / f"Poppins-{w}.ttf") for w in ("Bold", "Medium", "Regular"))
# theme from the Pran Rekha landing page
LAV, PURPLE, PINK, GRAY, INK = "0x968fe3", "0x6c63ba", "0xf5b8d4", "0x555555", "0x2b2b2b"
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30", "-an",
       # tag every segment bt709: the concat copies segment 0's header, and untagged plays grey in some players
       "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]

def tf(name, text):
    p = TMP / f"{name}.txt"
    p.write_text(text, encoding="utf-8")
    return ff(p)

def run(args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)

def fades(d, fade_in=True):  # no fade-in on the opening card: a fade from black reads as a grey start
    out = f"fade=out:st={d-0.35:.2f}:d=0.35"
    return f"fade=in:st=0:d=0.35,{out}" if fade_in else out

def band(i, tag, title, sub, h=200):
    # white lower third; also hides the old demo's burned-in captions
    return (f"drawbox=x=0:y=ih-{h}:w=iw:h={h}:color=white:t=fill,"
            f"drawbox=x=0:y=ih-{h}:w=iw:h=10:color={LAV}:t=fill,"
            f"drawtext=fontfile='{MED}':textfile='{tf(f'{i}t', tag.upper())}':fontcolor={INK}:fontsize=24:"
            f"box=1:boxcolor={PINK}:boxborderw=10|22:x=92:y=h-168,"
            f"drawtext=fontfile='{BOLD}':textfile='{tf(f'{i}h', title)}':fontcolor={PURPLE}:fontsize=50:x=80:y=h-128,"
            f"drawtext=fontfile='{REG}':textfile='{tf(f'{i}s', sub)}':fontcolor={GRAY}:fontsize=28:x=82:y=h-56")

FIT = f"scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color={LAV},setsar=1"

def clip(i, src, ss, d, tag, title, sub, speed=1.0):
    h = 290 if src == "full-demo.mp4" else 200  # full-demo has its own captions near the bottom
    vf = f"setpts=PTS/{speed},{FIT},{band(i, tag, title, sub, h)},{fades(d)}"
    run(["-ss", str(ss), "-i", str(MEDIA / src), "-t", str(d), "-vf", vf, *ENC, str(TMP / f"{i:02d}.mp4")])

def phone(i, src, ss, d, tag, title, sub):
    fc = (f"color=c={LAV}:s=1920x1080:d={d}[bg];[0:v]scale=-2:840[fg];[bg][fg]overlay=(W-w)/2:24:shortest=1,"
          f"setsar=1,{band(i, tag, title, sub)},{fades(d)}")
    run(["-ss", str(ss), "-i", str(MEDIA / src), "-t", str(d), "-filter_complex", fc, *ENC, str(TMP / f"{i:02d}.mp4")])

def card(i, d, big, small, pill, logo=True):
    # lavender page, white card, pink pill overlapping its bottom edge (as on the landing page)
    top, ch = (200, 560) if logo else (300, 380)
    ty = top + (300 if logo else 90)
    fc = (f"color=c={LAV}:s=1920x1080:d={d},"
          f"drawbox=x=310:y={top}:w=1300:h={ch}:color=white:t=fill[bg];[1:v]scale=700:-1[l];"
          f"[bg][l]overlay=(W-w)/2:{top + 70 if logo else -1000},"
          f"drawtext=fontfile='{BOLD}':textfile='{tf(f'{i}b', big)}':fontcolor={PURPLE}:fontsize=72:x=(w-text_w)/2:y={ty},"
          f"drawtext=fontfile='{REG}':textfile='{tf(f'{i}s', small)}':fontcolor={GRAY}:fontsize=36:x=(w-text_w)/2:y={ty + 110},"
          f"drawtext=fontfile='{MED}':textfile='{tf(f'{i}p', pill.upper())}':fontcolor={INK}:fontsize=32:"
          f"box=1:boxcolor={PINK}:boxborderw=22|44:x=(w-text_w)/2:y={top + ch - 18},"
          f"{fades(d, i > 0)},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p")
    run(["-f", "lavfi", "-i", f"color=c=black:s=16x16:d={d}", "-loop", "1", "-t", str(d), "-i", str(LOGO),
         "-filter_complex", fc, "-t", str(d), *ENC, str(TMP / f"{i:02d}.mp4")])

# (segment, duration, Nepali voiceover line): totals 49 s
S = [
    (lambda i: card(i, 5, "One unified health record", "Patient-approved. Source-linked. Ready in one tap.",
                    "Because emergencies do not come with an alert"), 5,
     "Namaste, hami Pran Rekha. Emergency kahile pani bhanera aaudaina."),
    # Hardware
    (lambda i: clip(i, "rfid-enrollment.mp4", 15.5, 4, "What we sell · Hardware", "Pran Rekha RFID reader", "RC522 reader + Raspberry Pi + LCD, paired to the paramedic app"), 4,
     "Yo hamro hardware: RFID scanner, Raspberry Pi ra LCD."),
    (lambda i: clip(i, "rfid-enrollment.mp4", 29.5, 4, "Hardware", "One card tap finds the record", "The card UID is sent to the server; it locates, never proves identity"), 4,
     "Card tap garne bittikai server le record bhetaauchha."),
    (lambda i: clip(i, "rfid-enrollment.mp4", 34, 5, "Hardware", "LCD shows only patient-approved info", "Name and allergies, cleared after a few seconds", speed=1.4), 5,
     "LCD ma patient le approve gareko naam ra allergy matra dekhinchha."),
    # Platform workflows
    (lambda i: clip(i, "full-demo.mp4", 6.5, 4.5, "Workflow 1 · Hospital", "Hospital registers the patient", "Account, QR locator, RFID card and consented face photo"), 4.5,
     "Hospital le patient lai register garchha, card ra QR sanga."),
    (lambda i: clip(i, "full-demo.mp4", 26, 5, "Workflow 2 · Lab", "Lab scans a report with on-device OCR", "Every line checked against the original, then signed", speed=1.3), 5,
     "Lab le report scan garchha, phone mai OCR le line-by-line padhchha."),
    (lambda i: clip(i, "full-demo.mp4", 41.5, 4, "Workflow 3 · Patient", "All records in one place", "Each entry shows who signed it, when, and the source"), 4,
     "Sabai record ek thau ma, source sahit."),
    (lambda i: clip(i, "full-demo.mp4", 47.5, 4.5, "Workflow 3 · Patient", "Patient chooses what responders may see", "Change or revoke sharing at any time"), 4.5,
     "Responders le ke herna paaune, patient aafai decide garchha."),
    (lambda i: phone(i, "patient-app-phone.mp4", 9.0, 4, "Patient app", "Your whole record in your pocket", "Allergies first, every entry signed and source-linked"), 4,
     "Aafno pura health record, aafnai phone ma."),
    (lambda i: clip(i, "full-demo.mp4", 82.5, 4.5, "Workflow 4 · Hospital", "ER gets a pre-arrival alert", "ETA, blood group and allergies before the ambulance arrives"), 4.5,
     "Ambulance pugnu agadi nai ER tayar hunchha."),
    (lambda i: clip(i, "full-demo.mp4", 100.4, 4.5, "Workflow 5 · Patient", "Every access is logged", "The patient sees who opened the record, when and why", speed=0.4), 4.5,
     "Kasle record kholyo, patient le sabai herna sakchha. Pran Rekha."),
]
TOTAL = sum(d for _, d, _ in S)
assert abs(TOTAL - 49) < 0.01, TOTAL
# speakability: <= 2.6 words/s over the scene minus its fades, a calm pitch pace
for _, d, vo in S:
    assert len(vo.split()) / (d - 0.5) <= 2.6, f"too fast to speak in {d}s: {vo}"

# speaker sheet, generated from the same table so timings never drift
rows, t = [], 0.0
for _, d, vo in S:
    rows.append(f"| {int(t // 60)}:{t % 60:04.1f} – {int((t + d) // 60)}:{(t + d) % 60:04.1f} | {vo} |")
    t += d
(ROOT / "presentation/pitch-demo-script.md").write_text(
    f"# Pran Rekha — pitch video voiceover (Nepali, {TOTAL:g} s)\n\n"
    "For `media/pitch-demo.mp4`. Start speaking each line when its scene starts; every line fits with room to breathe.\n\n"
    "| Time | Bolne line |\n|---|---|\n" + "\n".join(rows) + "\n", encoding="utf-8")

for i, (make, _, _) in enumerate(S):
    make(i)
    print("segment", i, "done")

lst = TMP / "list.txt"
lst.write_text("".join(f"file '{(TMP / f'{i:02d}.mp4').as_posix()}'\n" for i in range(len(S))))
# soft generated ambient pad so the video is not silent (no music licensing)
pad = (f"aevalsrc='0.05*sin(2*PI*220*t)+0.04*sin(2*PI*261.63*t)+0.035*sin(2*PI*329.63*t)+0.02*sin(2*PI*110*t)"
       f"*(1+0.3*sin(2*PI*0.25*t))':s=48000:d={TOTAL}")
run(["-f", "concat", "-safe", "0", "-i", str(lst), "-f", "lavfi", "-i", pad,
     "-af", f"afade=in:st=0:d=2,afade=out:st={TOTAL - 3}:d=3,lowpass=f=1200", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", *ENC[-8:],
     "-shortest", "-movflags", "+faststart", str(OUT)])
print("wrote", OUT)
