from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_PATH = DATA_DIR / "raw_sections.jsonl"
CHUNKS_PATH = DATA_DIR / "chunks.jsonl"

WIKI_BASE = "https://en.wikipedia.org/wiki/"
USER_AGENT = "f1-rag-bot/1.0 (educational project; contact: your-email@example.com)"
REQUEST_DELAY_SECONDS = 1.0  # be polite to the server

# Wikipedia article titles to ingest. Missing pages are skipped with a warning.
ARTICLES = [
    # Sport & rules
    "Formula_One", "Formula_One_regulations", "Formula_One_car", "Formula_One_tyres",
    "Formula_One_engines", "Drag_reduction_system", "Safety_car", "Pit_stop",
    "Racing_flag", "Formula_One_World_Championship",
    # Drivers
    "Lewis_Hamilton", "Michael_Schumacher", "Ayrton_Senna", "Max_Verstappen",
    "Sebastian_Vettel", "Alain_Prost", "Juan_Manuel_Fangio", "Niki_Lauda",
    "Fernando_Alonso", "Jim_Clark", "Jackie_Stewart",
    # Teams
    "Scuderia_Ferrari", "McLaren", "Mercedes-Benz_in_Formula_One",
    "Red_Bull_Racing", "Williams_Racing", "Lotus_F1",
    # Circuits
    "Circuit_de_Monaco", "Silverstone_Circuit", "Monza_Circuit",
    "Circuit_de_Spa-Francorchamps", "Suzuka_International_Racing_Course",
]

# Chunking
MAX_CHUNK_CHARS = 900
CHUNK_OVERLAP_CHARS = 150
