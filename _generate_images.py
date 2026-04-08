"""Generate UE5-style mock-up images for the FANTASIA wiki."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
os.makedirs(OUT, exist_ok=True)

# ── Scale factor for high-res output ──────────────────────────────────
S = 2  # 2x resolution

# ── Fonts ──────────────────────────────────────────────────────────────
FONT_PATH = "C:/Windows/Fonts/segoeui.ttf"
FONT_BOLD = "C:/Windows/Fonts/segoeuib.ttf"
def font(size):
    return ImageFont.truetype(FONT_PATH, int(size * S))
def font_bold(size):
    try:
        return ImageFont.truetype(FONT_BOLD, int(size * S))
    except:
        return font(size)

# ── UE5 Color Palette ─────────────────────────────────────────────────
BG           = (34, 34, 34)
PANEL_BG     = (56, 56, 56)
ROW_EVEN     = (51, 51, 51)
ROW_ODD      = (45, 45, 45)
HEADER_BG    = (40, 40, 40)
FIELD_BG     = (26, 26, 26)
FIELD_BORDER = (60, 60, 60)
TEXT_LABEL   = (190, 190, 190)
TEXT_VALUE   = (220, 220, 220)
TEXT_HEADER  = (220, 220, 220)
TEXT_DIM     = (140, 140, 140)
ACCENT       = (0, 160, 220)
ARROW_COL    = (160, 160, 160)

# Blueprint node colors
NODE_BG      = (30, 30, 30, 230)
NODE_BORDER  = (50, 50, 50)
FUNC_HEADER  = (24, 80, 120)
EVENT_HEADER = (120, 20, 20)
PURE_HEADER  = (40, 100, 50)
EXEC_PIN     = (255, 255, 255)
WIRE_COLOR   = (200, 200, 200)

# Pin type colors
PIN_BOOL     = (140, 0, 0)
PIN_STRING   = (240, 0, 200)
PIN_INT      = (60, 210, 170)
PIN_FLOAT    = (120, 250, 80)
PIN_STRUCT   = (0, 120, 210)
PIN_OBJECT   = (0, 80, 200)
PIN_ARRAY    = (200, 120, 50)
PIN_ENUM     = (0, 160, 120)
PIN_MAP      = (200, 80, 80)
PIN_EXEC     = (255, 255, 255)

GRID_BG      = (30, 30, 30)
GRID_LINE    = (38, 38, 38)
GRID_LINE2   = (45, 45, 45)

# ── CONFIG PANEL RENDERER ─────────────────────────────────────────────

def draw_config_panel(title, sections, width=560):
    """
    Draw a UE5-style Details/Properties panel.

    sections: list of (section_name, [(label, value, type), ...])
    type: 'text', 'bool', 'enum', 'int', 'float', 'multiline', 'map'
    """
    width = width * S
    ROW_H = 26 * S
    SECTION_H = 28 * S
    PADDING = 8 * S
    LABEL_X = 16 * S
    VALUE_X = width // 2 + 10 * S
    VALUE_W = width - VALUE_X - 12 * S

    # Calculate total height
    total_rows = sum(len(fields) for _, fields in sections)
    total_sections = len(sections)
    h = PADDING + total_sections * SECTION_H + total_rows * ROW_H + PADDING + 4

    img = Image.new("RGB", (width, h), PANEL_BG)
    d = ImageDraw.Draw(img)
    f_label = font(12)
    f_value = font(11)
    f_header = font_bold(12)
    f_arrow = font(10)

    y = PADDING
    row_idx = 0
    for sec_name, fields in sections:
        # Section header
        d.rectangle([0, y, width, y + SECTION_H], fill=HEADER_BG)
        d.line([0, y, width, y], fill=(65, 65, 65))
        d.text((LABEL_X, y + 6*S), "\u25BC", fill=ARROW_COL, font=f_arrow)
        d.text((LABEL_X + 16*S, y + 6*S), sec_name, fill=TEXT_HEADER, font=f_header)
        y += SECTION_H

        for label, value, ftype in fields:
            bg = ROW_EVEN if row_idx % 2 == 0 else ROW_ODD
            d.rectangle([0, y, width, y + ROW_H], fill=bg)
            # Separator line
            d.line([0, y, width, y], fill=(38, 38, 38))

            # Label
            d.text((LABEL_X + 16*S, y + 5*S), label, fill=TEXT_LABEL, font=f_label)

            # Value field
            fx = VALUE_X
            fy = y + 3*S
            fw = VALUE_W
            fh = ROW_H - 6*S

            if ftype == "bool":
                # UE5-style checkbox: rounded rect with white checkmark
                cs = fh - 2*S
                cx = fx + 2*S
                cy = fy + 1*S
                d.rounded_rectangle([cx, cy, cx + cs, cy + cs], radius=2*S, outline=FIELD_BORDER, fill=FIELD_BG)
                if value.lower() in ("true", "yes", "1"):
                    # Draw a proper checkmark with lines
                    d.rounded_rectangle([cx, cy, cx + cs, cy + cs], radius=2*S, outline=(80, 80, 80), fill=(40, 40, 40))
                    # Checkmark path: start bottom-left, go to bottom-center, then up-right
                    mx, my = cx + cs * 0.22, cy + cs * 0.52
                    bx, by = cx + cs * 0.42, cy + cs * 0.75
                    ex, ey = cx + cs * 0.82, cy + cs * 0.25
                    lw = max(2, S)
                    d.line([(mx, my), (bx, by), (ex, ey)], fill=(255, 255, 255), width=lw + 1)
            elif ftype == "enum":
                d.rectangle([fx, fy, fx + fw, fy + fh], fill=FIELD_BG, outline=FIELD_BORDER)
                d.text((fx + 4*S, fy + 1*S), value, fill=TEXT_VALUE, font=f_value)
                # Dropdown arrow
                ax = fx + fw - 14*S
                d.text((ax, fy + 1*S), "\u25BC", fill=TEXT_DIM, font=font(8))
            elif ftype == "multiline":
                mh = fh + 12*S
                d.rectangle([fx, fy, fx + fw, fy + mh], fill=FIELD_BG, outline=FIELD_BORDER)
                d.text((fx + 4*S, fy + 1*S), value[:40] + ("..." if len(value) > 40 else ""), fill=TEXT_VALUE, font=f_value)
            elif ftype == "map":
                d.rectangle([fx, fy, fx + fw, fy + fh], fill=FIELD_BG, outline=FIELD_BORDER)
                d.text((fx + 4*S, fy + 1*S), "0 Map elements", fill=TEXT_DIM, font=f_value)
            else:
                d.rectangle([fx, fy, fx + fw, fy + fh], fill=FIELD_BG, outline=FIELD_BORDER)
                d.text((fx + 4*S, fy + 1*S), str(value), fill=TEXT_VALUE, font=f_value)

            y += ROW_H
            row_idx += 1

    # Bottom border
    d.line([0, h - 1, width, h - 1], fill=(65, 65, 65))
    return img


# ── BLUEPRINT NODE RENDERER ───────────────────────────────────────────

def draw_bp_node(d, x, y, name, node_type, inputs, outputs, compact=False):
    """
    Draw a single blueprint node.

    node_type: 'function', 'event', 'pure'
    inputs/outputs: [(pin_name, pin_color, is_exec), ...]
    Returns (width, height) of the node.
    """
    PIN_R = 5 * S
    ROW_H = 22 * S
    HEADER_H = 28 * S
    PAD_X = 14 * S
    f_title = font_bold(12)
    f_pin = font(10)

    max_pins = max(len(inputs), len(outputs))
    node_h = HEADER_H + max_pins * ROW_H + 8 * S
    if compact:
        node_h = HEADER_H + max(len(inputs), len(outputs)) * ROW_H + 4 * S

    # Measure text widths
    in_widths = [d.textlength(p[0], font=f_pin) for p in inputs] if inputs else [0]
    out_widths = [d.textlength(p[0], font=f_pin) for p in outputs] if outputs else [0]
    name_lines = name.split("\n")
    title_w = max(d.textlength(line, font=f_title) for line in name_lines)
    extra_header = (len(name_lines) - 1) * 14 * S

    min_w = max(title_w + 50*S, max(in_widths) + max(out_widths) + 70*S, 160*S)
    node_w = int(min_w)
    node_h += extra_header

    # Node body
    d.rounded_rectangle([x, y, x + node_w, y + node_h], radius=6*S, fill=(22, 22, 22), outline=NODE_BORDER)

    # Header
    hdr_color = FUNC_HEADER if node_type == "function" else (EVENT_HEADER if node_type == "event" else PURE_HEADER)
    hdr_h = HEADER_H + extra_header
    d.rounded_rectangle([x, y, x + node_w, y + hdr_h], radius=6*S, fill=hdr_color)
    d.rectangle([x, y + hdr_h - 8*S, x + node_w, y + hdr_h], fill=hdr_color)

    # Icon
    icon = "f" if node_type == "function" else ("E" if node_type == "event" else "=")
    icon_col = (255, 255, 255) if node_type != "pure" else (200, 255, 200)
    d.text((x + 10*S, y + 6*S), icon, fill=icon_col, font=font_bold(13))
    for li, line in enumerate(name_lines):
        d.text((x + 26*S, y + 6*S + li * 14*S), line, fill=(255, 255, 255), font=f_title)

    # Input pins
    py = y + hdr_h + 6*S
    for pin_name, pin_color, is_exec in inputs:
        px = x + 2*S
        if is_exec:
            pts = [(px, py + PIN_R - 4*S), (px + 8*S, py + PIN_R), (px, py + PIN_R + 4*S)]
            d.polygon(pts, fill=pin_color)
        else:
            d.ellipse([px, py + PIN_R - 4*S, px + 8*S, py + PIN_R + 4*S], fill=pin_color, outline=(80, 80, 80))
        d.text((px + 14*S, py), pin_name, fill=TEXT_LABEL, font=f_pin)
        py += ROW_H

    # Output pins
    py = y + hdr_h + 6*S
    for pin_name, pin_color, is_exec in outputs:
        px = x + node_w - 2*S
        if is_exec:
            pts = [(px - 8*S, py + PIN_R - 4*S), (px, py + PIN_R), (px - 8*S, py + PIN_R + 4*S)]
            d.polygon(pts, fill=pin_color)
        else:
            d.ellipse([px - 8*S, py + PIN_R - 4*S, px, py + PIN_R + 4*S], fill=pin_color, outline=(80, 80, 80))
        tw = d.textlength(pin_name, font=f_pin)
        d.text((px - 14*S - tw, py), pin_name, fill=TEXT_LABEL, font=f_pin)
        py += ROW_H

    return node_w, node_h


def draw_blueprint_canvas(nodes_spec, canvas_w=700, padding=30):
    """
    Draw multiple blueprint nodes on a grid canvas.

    nodes_spec: [(name, type, inputs, outputs), ...]
    """
    canvas_w = canvas_w * S
    padding = padding * S
    # First pass: measure nodes
    tmp = Image.new("RGB", (1, 1))
    tmp_d = ImageDraw.Draw(tmp)
    measurements = []
    for name, ntype, inputs, outputs in nodes_spec:
        f_title = font_bold(12)
        f_pin = font(10)
        name_lines = name.split("\n")
        extra_hdr = (len(name_lines) - 1) * 14 * S
        max_pins = max(len(inputs), len(outputs))
        h = 28*S + extra_hdr + max_pins * 22*S + 8*S
        in_w = max([tmp_d.textlength(p[0], font=f_pin) for p in inputs] + [0]) if inputs else 0
        out_w = max([tmp_d.textlength(p[0], font=f_pin) for p in outputs] + [0]) if outputs else 0
        title_w = max(tmp_d.textlength(line, font=f_title) for line in name_lines)
        w = int(max(title_w + 50*S, in_w + out_w + 70*S, 160*S))
        measurements.append((w, h))

    # Layout: place nodes side by side with spacing
    gap = 30 * S
    total_w = sum(m[0] for m in measurements) + gap * (len(measurements) - 1) + padding * 2
    max_h = max(m[1] for m in measurements) + padding * 2
    canvas_w = max(canvas_w, total_w)

    img = Image.new("RGB", (canvas_w, max_h), GRID_BG)
    d = ImageDraw.Draw(img)

    # Grid lines
    gs = 16 * S
    gs2 = 128 * S
    for gx in range(0, canvas_w, gs):
        col = GRID_LINE2 if gx % gs2 == 0 else GRID_LINE
        d.line([gx, 0, gx, max_h], fill=col)
    for gy in range(0, max_h, gs):
        col = GRID_LINE2 if gy % gs2 == 0 else GRID_LINE
        d.line([0, gy, canvas_w, gy], fill=col)

    # Draw nodes
    x = padding
    for i, (name, ntype, inputs, outputs) in enumerate(nodes_spec):
        ny = padding
        nw, nh = draw_bp_node(d, x, ny, name, ntype, inputs, outputs)
        x += nw + gap

    return img


# ── IMAGE DEFINITIONS ─────────────────────────────────────────────────

def gen_all():
    print("Generating FANTASIA wiki images...")

    # ─── CONFIG PANELS ────────────────────────────────────────────

    # 1. WhisperCaptureComponent
    img = draw_config_panel("Whisper Audio Capture", [
        ("Transcription Config", [
            ("Language", "Auto", "enum"),
            ("Task", "Transcribe", "enum"),
            ("Num Threads", "0", "int"),
            ("Max Segment Length", "0", "int"),
            ("Token Timestamps", "false", "bool"),
            ("Initial Prompt", "", "text"),
            ("Suppress Non Speech", "true", "bool"),
            ("Temperature", "0.0", "float"),
        ]),
        ("Streaming", [
            ("Streaming Mode", "false", "bool"),
            ("Streaming Interval Seconds", "5.0", "float"),
            ("Streaming Overlap Seconds", "1.0", "float"),
            ("Max Buffer Duration Seconds", "30.0", "float"),
        ]),
        ("Voice Activity Detection", [
            ("Vad Energy Threshold", "0.01", "float"),
            ("Auto Detect Speech", "true", "bool"),
            ("Silence Timeout Seconds", "1.5", "float"),
        ]),
        ("Audio", [
            ("Audio Device Index", "-1", "int"),
        ]),
    ])
    img.save(os.path.join(OUT, "whisper_capture_config.png"))
    print("  whisper_capture_config.png")

    # 2. OpenAICompatibleComponent
    img = draw_config_panel("OpenAI Compatible", [
        ("Config", [
            ("URL", "https://api.openai.com/v1/chat/completions", "text"),
            ("API Key", "", "text"),
            ("Default Model", "gpt-4-turbo-preview", "text"),
            ("Timeout Seconds", "60", "int"),
            ("Requires Auth", "true", "bool"),
        ]),
    ])
    img.save(os.path.join(OUT, "openai_compatible_config.png"))
    print("  openai_compatible_config.png")

    # 3. LangGraphComponent
    img = draw_config_panel("Lang Graph", [
        ("Configuration", [
            ("Endpoint", "", "text"),
            ("Port", "0", "int"),
        ]),
    ])
    img.save(os.path.join(OUT, "langgraph_config.png"))
    print("  langgraph_config.png")

    # 4. RESTTTSComponent
    img = draw_config_panel("REST TTS", [
        ("Configuration", [
            ("URL", "", "text"),
            ("Headers", "", "map"),
            ("Body Template", "", "multiline"),
            ("Sample Rate", "16000", "int"),
            ("Streaming", "false", "bool"),
        ]),
        ("Audio2Face", [
            ("A2F Pointer", "None", "text"),
            ("Emotion Parameters", "", "text"),
            ("A2F Parameters", "None", "text"),
            ("A2F Provider", "None", "text"),
        ]),
    ])
    img.save(os.path.join(OUT, "rest_tts_config.png"))
    print("  rest_tts_config.png")

    # 5. ElevenLabsTTSComponent
    img = draw_config_panel("ElevenLabs TTS", [
        ("Configuration", [
            ("Voice ID", "", "text"),
            ("Model ID", "", "text"),
            ("Key", "", "text"),
        ]),
        ("Voice Settings", [
            ("Stability", "0.0", "float"),
            ("Similarity Boost", "0.0", "float"),
            ("Style", "0.0", "float"),
            ("Use Speaker Boost", "false", "bool"),
        ]),
    ])
    img.save(os.path.join(OUT, "elevenlabs_config.png"))
    print("  elevenlabs_config.png")

    # 6. Neo4j (updated for Bolt)
    img = draw_config_panel("Neo4j", [
        ("Configuration", [
            ("Endpoint", "localhost", "text"),
            ("Port", "7687", "int"),
            ("User", "neo4j", "text"),
            ("Password", "", "text"),
            ("Use SSL", "false", "bool"),
        ]),
    ])
    img.save(os.path.join(OUT, "neo4j_config.png"))
    print("  neo4j_config.png")

    # 9. SWIPrologComponent
    img = draw_config_panel("SWI Prolog", [
        ("Events", [
            ("Solution Available", "(USWIPrologSolution*)", "text"),
            ("All Solutions Ready", "(TArray<USWIPrologSolution*>)", "text"),
            ("Query Failed", "(FString)", "text"),
        ]),
    ])
    img.save(os.path.join(OUT, "prolog_component_config.png"))
    print("  prolog_component_config.png")

    # 12. LibSVM
    img = draw_config_panel("Lib SVM", [
        ("SVM Parameters", [
            ("SVM Type", "C_SVC", "enum"),
            ("Kernel Type", "RBF", "enum"),
            ("C", "1.0", "float"),
            ("Gamma", "0.0", "float"),
            ("Degree", "3.0", "float"),
            ("Coef0", "0.0", "float"),
            ("Nu", "0.5", "float"),
            ("SVR Epsilon", "0.1", "float"),
            ("Cachesize", "100.0", "float"),
            ("Epsilon", "0.001", "float"),
            ("Shrinking", "true", "bool"),
        ]),
        ("Training Data", [
            ("Training Set", "", "map"),
        ]),
    ])
    img.save(os.path.join(OUT, "libsvm_config.png"))
    print("  libsvm_config.png")

    # ─── BLUEPRINT NODES ──────────────────────────────────────────

    E = PIN_EXEC

    # 7. Neo4j Submit Query
    img = draw_blueprint_canvas([
        ("Submit Query", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Query", PIN_STRING, False),
          ("Operation", PIN_ENUM, False), ("Transaction ID", PIN_STRING, False),
          ("Parameters", PIN_MAP, False), ("Database", PIN_STRING, False)],
         [("", E, True)]),
    ], canvas_w=340)
    img.save(os.path.join(OUT, "neo4j_functions.png"))
    print("  neo4j_functions.png")

    # 8. Neo4j Events
    img = draw_blueprint_canvas([
        ("Incoming Response", "event",
         [],
         [("", E, True), ("Neo4j Response", PIN_STRUCT, False)]),
    ], canvas_w=300)
    img.save(os.path.join(OUT, "neo4j_events.png"))
    print("  neo4j_events.png")

    # 10. Prolog Functions
    img = draw_blueprint_canvas([
        ("Submit Query String", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Query", PIN_STRING, False)],
         [("", E, True)]),
        ("Find All Solutions", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Query", PIN_STRING, False)],
         [("", E, True)]),
        ("Next Solution", "function",
         [("", E, True), ("Target", PIN_OBJECT, False)],
         [("", E, True)]),
    ])
    img.save(os.path.join(OUT, "prolog_functions.png"))
    print("  prolog_functions.png")

    # 11. Prolog Events
    img = draw_blueprint_canvas([
        ("Solution Available", "event",
         [],
         [("", E, True), ("Solution", PIN_OBJECT, False)]),
        ("All Solutions Ready", "event",
         [],
         [("", E, True), ("Solutions", PIN_ARRAY, False)]),
        ("Query Failed", "event",
         [],
         [("", E, True), ("Error Message", PIN_STRING, False)]),
    ])
    img.save(os.path.join(OUT, "prolog_events.png"))
    print("  prolog_events.png")

    # 13. LibSVM Functions
    img = draw_blueprint_canvas([
        ("Train", "function",
         [("", E, True), ("Target", PIN_OBJECT, False)],
         [("", E, True)]),
        ("Predict", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Samples", PIN_ARRAY, False)],
         [("", E, True), ("Return Value", PIN_ARRAY, False)]),
        ("Load", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Path", PIN_STRING, False)],
         [("", E, True)]),
    ])
    img.save(os.path.join(OUT, "libsvm_functions.png"))
    print("  libsvm_functions.png")

    # 14. LLM Functions (OpenAI-Compatible)
    img = draw_blueprint_canvas([
        ("Get Chat Completion", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Messages", PIN_ARRAY, False),
          ("Stream", PIN_BOOL, False), ("Model Override", PIN_STRING, False)],
         [("", E, True)]),
    ], canvas_w=340)
    img.save(os.path.join(OUT, "llm_functions.png"))
    print("  llm_functions.png")

    # 15. LLM Events
    img = draw_blueprint_canvas([
        ("Incoming GPT Response", "event",
         [],
         [("", E, True), ("GPT Response", PIN_STRING, False), ("Role", PIN_ENUM, False)]),
        ("Incoming GPT Stream\nResponse", "event",
         [],
         [("", E, True), ("GPT Response", PIN_STRING, False), ("Role", PIN_ENUM, False), ("End Stream", PIN_BOOL, False)]),
        ("Incoming Sentence\nResponse", "event",
         [],
         [("", E, True), ("GPT Response", PIN_STRING, False), ("Role", PIN_ENUM, False), ("End Stream", PIN_BOOL, False)]),
    ])
    img.save(os.path.join(OUT, "llm_events.png"))
    print("  llm_events.png")

    # 16. TTS Functions (shared)
    img = draw_blueprint_canvas([
        ("TTS Start", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Text", PIN_STRING, False), ("ID", PIN_STRING, False)],
         [("", E, True)]),
        ("Get Sound", "pure",
         [("Target", PIN_OBJECT, False), ("ID", PIN_STRING, False)],
         [("Return Value", PIN_OBJECT, False)]),
        ("Get Raw Sound", "pure",
         [("Target", PIN_OBJECT, False), ("ID", PIN_STRING, False)],
         [("Return Value", PIN_ARRAY, False)]),
    ])
    img.save(os.path.join(OUT, "tts_functions.png"))
    print("  tts_functions.png")

    # 17. TTS Events
    img = draw_blueprint_canvas([
        ("Synthesis Ready", "event",
         [],
         [("", E, True), ("ID", PIN_STRING, False)]),
        ("Partial Synthesis Ready", "event",
         [],
         [("", E, True), ("ID", PIN_STRING, False)]),
    ])
    img.save(os.path.join(OUT, "tts_events.png"))
    print("  tts_events.png")

    # ─── WHISPER: Subsystem config, functions, events; Capture functions/events; Library functions

    # WhisperSubsystem config
    img = draw_config_panel("Whisper Subsystem", [
        ("GPU", [
            ("Use GPU", "true", "bool"),
            ("GPU Device Index", "0", "int"),
        ]),
    ])
    img.save(os.path.join(OUT, "whisper_subsystem_config.png"))
    print("  whisper_subsystem_config.png")

    # WhisperSubsystem functions
    img = draw_blueprint_canvas([
        ("Load Model By Size", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Size", PIN_ENUM, False)],
         [("", E, True)]),
        ("Transcribe Audio File", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Wav File Path", PIN_STRING, False), ("Config", PIN_STRUCT, False)],
         [("", E, True)]),
        ("Transcribe Audio Data", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("PCM Data", PIN_ARRAY, False), ("Config", PIN_STRUCT, False)],
         [("", E, True)]),
        ("Is Model Loaded", "pure",
         [("Target", PIN_OBJECT, False)],
         [("Return Value", PIN_BOOL, False)]),
    ])
    img.save(os.path.join(OUT, "whisper_subsystem_functions.png"))
    print("  whisper_subsystem_functions.png")

    # WhisperSubsystem events
    img = draw_blueprint_canvas([
        ("On Model Loaded", "event",
         [],
         [("", E, True), ("Success", PIN_BOOL, False)]),
        ("On Transcription\nComplete", "event",
         [],
         [("", E, True), ("Result", PIN_STRUCT, False)]),
        ("On Segment Ready", "event",
         [],
         [("", E, True), ("Segment", PIN_STRUCT, False)]),
        ("On Status Changed", "event",
         [],
         [("", E, True), ("New Status", PIN_ENUM, False)]),
    ])
    img.save(os.path.join(OUT, "whisper_subsystem_events.png"))
    print("  whisper_subsystem_events.png")

    # WhisperCaptureComponent functions
    img = draw_blueprint_canvas([
        ("Start Capture", "function",
         [("", E, True), ("Target", PIN_OBJECT, False)],
         [("", E, True), ("Return Value", PIN_BOOL, False)]),
        ("Stop Capture", "function",
         [("", E, True), ("Target", PIN_OBJECT, False)],
         [("", E, True)]),
        ("Transcribe Buffer", "function",
         [("", E, True), ("Target", PIN_OBJECT, False)],
         [("", E, True)]),
        ("Calibrate Noise Floor", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Duration Seconds", PIN_FLOAT, False), ("Multiplier", PIN_FLOAT, False)],
         [("", E, True)]),
    ])
    img.save(os.path.join(OUT, "whisper_capture_functions.png"))
    print("  whisper_capture_functions.png")

    # WhisperCaptureComponent events
    img = draw_blueprint_canvas([
        ("On Capture\nTranscription Complete", "event",
         [],
         [("", E, True), ("Result", PIN_STRUCT, False)]),
        ("On Streaming Segment", "event",
         [],
         [("", E, True), ("Segment", PIN_STRUCT, False)]),
        ("On Noise Calibration\nComplete", "event",
         [],
         [("", E, True), ("Noise Level", PIN_FLOAT, False), ("New Threshold", PIN_FLOAT, False)]),
    ])
    img.save(os.path.join(OUT, "whisper_capture_events.png"))
    print("  whisper_capture_events.png")

    # WhisperBlueprintLibrary functions
    img = draw_blueprint_canvas([
        ("Get Full Text", "pure",
         [("Result", PIN_STRUCT, False)],
         [("Return Value", PIN_STRING, False)]),
        ("Format As SRT", "function",
         [("", E, True), ("Result", PIN_STRUCT, False)],
         [("", E, True), ("Return Value", PIN_STRING, False)]),
        ("Make Default Config", "pure",
         [],
         [("Return Value", PIN_STRUCT, False)]),
        ("Get Available Models", "function",
         [("", E, True)],
         [("", E, True), ("Return Value", PIN_ARRAY, False)]),
    ])
    img.save(os.path.join(OUT, "whisper_library_functions.png"))
    print("  whisper_library_functions.png")

    # ─── LANGGRAPH: functions + events

    img = draw_blueprint_canvas([
        ("Create LangGraph\nThread", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Thread ID", PIN_STRING, False)],
         [("", E, True)]),
        ("Delete LangGraph\nThread", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Thread ID", PIN_STRING, False)],
         [("", E, True)]),
        ("LangGraph Query", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Messages", PIN_ARRAY, False),
          ("Thread ID", PIN_STRING, False), ("Assistant ID", PIN_STRING, False),
          ("Model", PIN_STRING, False), ("Recursion Limit", PIN_INT, False), ("Stream", PIN_BOOL, False)],
         [("", E, True)]),
    ])
    img.save(os.path.join(OUT, "langgraph_functions.png"))
    print("  langgraph_functions.png")

    img = draw_blueprint_canvas([
        ("Incoming LangGraph\nResponse", "event",
         [],
         [("", E, True), ("LangGraph Response", PIN_STRING, False), ("Role", PIN_ENUM, False)]),
        ("Incoming LangGraph\nStream Response", "event",
         [],
         [("", E, True), ("LangGraph Response", PIN_STRING, False), ("Role", PIN_ENUM, False), ("End Stream", PIN_BOOL, False)]),
        ("LangGraph Thread\nCreate Response", "event",
         [],
         [("", E, True), ("Thread ID", PIN_STRING, False)]),
    ])
    img.save(os.path.join(OUT, "langgraph_events.png"))
    print("  langgraph_events.png")

    # ─── PROLOG HELPERS: function library

    img = draw_blueprint_canvas([
        ("Make Prolog Atom", "pure",
         [("Value", PIN_STRING, False)],
         [("Return Value", PIN_OBJECT, False)]),
        ("Make Prolog Variable", "pure",
         [("Name", PIN_STRING, False)],
         [("Return Value", PIN_OBJECT, False)]),
        ("Make Prolog Compound", "pure",
         [("Name", PIN_STRING, False), ("Arguments", PIN_ARRAY, False)],
         [("Return Value", PIN_OBJECT, False)]),
        ("Make Prolog List", "pure",
         [("Elements", PIN_ARRAY, False)],
         [("Return Value", PIN_OBJECT, False)]),
    ])
    img.save(os.path.join(OUT, "prolog_helpers.png"))
    print("  prolog_helpers.png")

    # ─── PGM: shared functions, BN-specific, ID-specific, events

    # Shared PGM functions
    img = draw_blueprint_canvas([
        ("Init", "function",
         [("", E, True), ("Target", PIN_OBJECT, False)],
         [("", E, True)]),
        ("Make Inference", "function",
         [("", E, True), ("Target", PIN_OBJECT, False)],
         [("", E, True)]),
        ("Get Posterior", "pure",
         [("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False)],
         [("Return Value", PIN_MAP, False)]),
        ("Get Entropy", "pure",
         [("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False)],
         [("Return Value", PIN_FLOAT, False)]),
    ])
    img.save(os.path.join(OUT, "pgm_shared_functions.png"))
    print("  pgm_shared_functions.png")

    # PGM construction functions
    img = draw_blueprint_canvas([
        ("Add Discretized\nVariable", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False),
          ("Description", PIN_STRING, False), ("Min Tick", PIN_FLOAT, False),
          ("Max Tick", PIN_FLOAT, False), ("N Points", PIN_FLOAT, False), ("Node Type", PIN_ENUM, False)],
         [("", E, True)]),
        ("Add Labelized\nVariable", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False),
          ("Description", PIN_STRING, False), ("Labels", PIN_ARRAY, False)],
         [("", E, True)]),
        ("Add Arc", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Parent", PIN_STRING, False), ("Child", PIN_STRING, False)],
         [("", E, True)]),
        ("Fill CPT", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False), ("Values", PIN_ARRAY, False)],
         [("", E, True)]),
    ])
    img.save(os.path.join(OUT, "pgm_construction_functions.png"))
    print("  pgm_construction_functions.png")

    # PGM evidence functions
    img = draw_blueprint_canvas([
        ("Erase All Evidence", "function",
         [("", E, True), ("Target", PIN_OBJECT, False)],
         [("", E, True)]),
        ("Erase Evidence", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False)],
         [("", E, True)]),
        ("Fill With", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False), ("Value", PIN_FLOAT, False)],
         [("", E, True)]),
        ("Erase", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False)],
         [("", E, True)]),
    ])
    img.save(os.path.join(OUT, "pgm_evidence_functions.png"))
    print("  pgm_evidence_functions.png")

    # PGM InferenceReady event
    img = draw_blueprint_canvas([
        ("Inference Ready", "event",
         [],
         [("", E, True)]),
    ], canvas_w=250)
    img.save(os.path.join(OUT, "pgm_events.png"))
    print("  pgm_events.png")

    # BN-specific functions
    img = draw_blueprint_canvas([
        ("Set BN", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Filename", PIN_STRING, False)],
         [("", E, True)]),
        ("Set Evidence", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False), ("Data", PIN_ARRAY, False)],
         [("", E, True)]),
        ("Get Markov Blanket\nNodes", "pure",
         [("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False)],
         [("Return Value", PIN_ARRAY, False)]),
        ("Write BIF", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("File", PIN_STRING, False)],
         [("", E, True)]),
    ])
    img.save(os.path.join(OUT, "bn_functions.png"))
    print("  bn_functions.png")

    # ID-specific functions
    img = draw_blueprint_canvas([
        ("Add Evidence", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False), ("Data", PIN_ARRAY, False)],
         [("", E, True)]),
        ("Fill Utility", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False), ("Values", PIN_ARRAY, False)],
         [("", E, True)]),
        ("Get MEU", "pure",
         [("Target", PIN_OBJECT, False)],
         [("Return Value", PIN_MAP, False)]),
        ("Optimal Decision", "pure",
         [("Target", PIN_OBJECT, False), ("Variable", PIN_STRING, False)],
         [("Return Value", PIN_MAP, False)]),
    ])
    img.save(os.path.join(OUT, "id_functions.png"))
    print("  id_functions.png")

    # ─── KDE: functions

    img = draw_blueprint_canvas([
        ("Set Data", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("New Data", PIN_ARRAY, False)],
         [("", E, True)]),
        ("Evaluate", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Point", PIN_FLOAT, False)],
         [("", E, True), ("Return Value", PIN_FLOAT, False)]),
        ("Get PDF", "pure",
         [("Target", PIN_OBJECT, False), ("Min", PIN_FLOAT, False), ("Max", PIN_FLOAT, False), ("Points", PIN_INT, False)],
         [("Return Value", PIN_MAP, False)]),
    ])
    img.save(os.path.join(OUT, "kde_functions.png"))
    print("  kde_functions.png")

    # ─── AUDIO2FACE: config + function

    img = draw_config_panel("NVidia Audio2Face", [
        ("Configuration", [
            ("Player A2F Name", "", "text"),
            ("URL", "localhost:50051", "text"),
        ]),
    ])
    img.save(os.path.join(OUT, "audio2face_config.png"))
    print("  audio2face_config.png")

    img = draw_blueprint_canvas([
        ("Send Audio", "function",
         [("", E, True), ("Target", PIN_OBJECT, False), ("Soundwave", PIN_OBJECT, False)],
         [("", E, True)]),
    ], canvas_w=300)
    img.save(os.path.join(OUT, "audio2face_functions.png"))
    print("  audio2face_functions.png")

    print(f"\nDone! Generated {len(os.listdir(OUT))} images in {OUT}")


if __name__ == "__main__":
    gen_all()
