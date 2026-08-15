# Complete question bank - DASS-42 items
QUESTION_BANK = {
    1: "I found myself getting upset by quite trivial things.",
    2: "I was aware of dryness of my mouth.",
    3: "I couldn't seem to experience any positive feeling at all.",
    4: "I experienced breathing difficulty (eg, excessively rapid breathing, breathlessness in the absence of physical exertion).",
    5: "I just couldn't seem to get going.",
    6: "I tended to over-react to situations.",
    7: "I had a feeling of shakiness (eg, legs going to give way).",
    8: "I found it difficult to relax.",
    9: "I found myself in situations that made me so anxious I was most relieved when they ended.",
    10: "I felt that I had nothing to look forward to.",
    11: "I found myself getting upset rather easily.",
    12: "I felt that I was using a lot of nervous energy.",
    13: "I felt sad and depressed.",
    14: "I found myself getting impatient when I was delayed in any way (eg, elevators, traffic lights, being kept waiting).",
    15: "I had a feeling of faintness.",
    16: "I felt that I had lost interest in just about everything.",
    17: "I felt I wasn't worth much as a person.",
    18: "I felt that I was rather touchy.",
    19: "I perspired noticeably (eg, hands sweaty) in the absence of high temperatures or physical exertion.",
    20: "I felt scared without any good reason.",
    21: "I felt that life wasn't worthwhile.",
    
}

# DASS-21 scale mapping
SCALE_ITEM_MAP = {
    "depressive_symptoms": [3, 5, 10, 13, 16, 17, 21, 24, 26, 31, 34, 37, 38, 42],
    "anxiety_symptoms": [2, 4, 7, 9, 15, 19, 20, 23, 25, 28, 30, 36, 40, 41],
    "stress_related_symptoms": [1, 6, 8, 11, 12, 14, 18, 22, 27, 29, 32, 33, 35, 39]
}

# DASS-42 severity thresholds (scores are doubled from DASS-21)
SEVERITY_THRESHOLDS = {
    "depressive_symptoms": [(0, 9, "Normal"), (10, 13, "Mild"), (14, 20, "Moderate"), (21, 27, "Severe"), (28, 100, "Extremely Severe")],
    "anxiety_symptoms": [(0, 7, "Normal"), (8, 9, "Mild"), (10, 14, "Moderate"), (15, 19, "Severe"), (20, 100, "Extremely Severe")],
    "stress_related_symptoms": [(0, 14, "Normal"), (15, 18, "Mild"), (19, 25, "Moderate"), (26, 33, "Severe"), (34, 100, "Extremely Severe")]
}