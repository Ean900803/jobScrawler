from app.parser.jieba_setup import init_jieba

# ── 關鍵字定義 ──────────────────────────────────────────────────────────────

PROGRAMMING_LANGUAGES: dict[str, list[str]] = {
    "Python":     ["python", "Python"],
    "JavaScript": ["javascript", "js", "JavaScript", "JS"],
    "TypeScript": ["typescript", "ts", "TypeScript", "TS"],
    "Java":       ["java", "Java"],
    "C#":         ["c#", "C#", "csharp"],
    "C++":        ["c++", "C++", "cpp"],
    "Go":         ["golang", "go lang", "Go", "Golang"],
    "Rust":       ["rust", "Rust"],
    "PHP":        ["php", "PHP"],
    "Ruby":       ["ruby", "Ruby"],
    "Kotlin":     ["kotlin", "Kotlin"],
    "Swift":      ["swift", "Swift"],
    "Scala":      ["scala", "Scala"],
    "Dart":       ["dart", "Dart"],
    "R":          [" R ", "R語言", "R language"],
}

FRAMEWORKS: dict[str, list[str]] = {
    "React":         ["react", "React", "ReactJS", "React.js"],
    "Vue":           ["vue", "Vue", "Vue.js", "VueJS"],
    "Angular":       ["angular", "Angular", "AngularJS"],
    "Next.js":       ["next.js", "Next.js", "nextjs", "NextJS"],
    "Nuxt.js":       ["nuxt.js", "Nuxt.js", "nuxtjs"],
    "Svelte":        ["svelte", "Svelte"],
    "FastAPI":       ["fastapi", "FastAPI"],
    "Django":        ["django", "Django"],
    "Flask":         ["flask", "Flask"],
    "Spring Boot":   ["spring boot", "Spring Boot", "SpringBoot"],
    "Laravel":       ["laravel", "Laravel"],
    "Express":       ["express", "Express", "Express.js"],
    "NestJS":        ["nestjs", "NestJS", "Nest.js"],
    "Rails":         ["rails", "Rails", "Ruby on Rails"],
    ".NET":          [".net", ".NET", "asp.net", "ASP.NET"],
    "Flutter":       ["flutter", "Flutter"],
    "React Native":  ["react native", "React Native"],
}

AI_SKILLS: list[str] = [
    "ChatGPT", "chatgpt",
    "Prompt Engineering", "prompt engineering", "Prompt",
    "LLM", "llm", "大語言模型",
    "RAG", "rag", "檢索增強",
    "LangChain", "langchain",
    "LlamaIndex", "llamaindex",
    "AI Agent", "ai agent",
    "Copilot", "copilot",
    "機器學習", "Machine Learning", "machine learning",
    "深度學習", "Deep Learning", "deep learning",
    "自然語言處理", "NLP", "nlp",
    "電腦視覺", "Computer Vision",
    "OpenAI", "openai",
    "Hugging Face", "huggingface",
    "TensorFlow", "tensorflow",
    "PyTorch", "pytorch",
    "Fine-tuning", "fine tuning", "微調",
    "向量資料庫", "Vector Database",
    "Embedding", "embedding",
    "Transformer", "transformer",
    "生成式AI", "Generative AI",
    "人工智慧",
]

WFH_KEYWORDS: list[str] = [
    "遠端工作", "遠距工作", "居家辦公", "WFH", "Work From Home",
    "work from home", "混合辦公", "彈性辦公", "遠端", "遠距",
]


# ── 提取器 ───────────────────────────────────────────────────────────────────

def _contains_any(text: str, keywords: list[str]) -> bool:
    text_lower = text.lower()
    for kw in keywords:
        if kw.lower() in text_lower:
            return True
    return False


def extract_programming_languages(text: str) -> list[str]:
    found: list[str] = []
    for lang, aliases in PROGRAMMING_LANGUAGES.items():
        if _contains_any(text, aliases):
            found.append(lang)
    return found


def extract_frameworks(text: str) -> list[str]:
    found: list[str] = []
    for framework, aliases in FRAMEWORKS.items():
        if _contains_any(text, aliases):
            found.append(framework)
    return found


def extract_if_need_ai_skill(text: str) -> bool:
    return _contains_any(text, AI_SKILLS)


def extract_if_wfh(text: str) -> bool:
    return _contains_any(text, WFH_KEYWORDS)


def extract_skills(job: dict) -> dict:
    """
    接收一筆職缺 dict，回傳補充了技能欄位的新 dict。
    使用 job_title + raw_description + tags 作為來源。
    """
    init_jieba()

    tags_text = " ".join(job.get("tags", []) if isinstance(job.get("tags"), list) else [])
    full_text = " ".join([
        job.get("job_title", ""),
        job.get("raw_description", ""),
        tags_text,
    ])

    return {
        **job,
        "programming_language": extract_programming_languages(full_text),
        "framework":            extract_frameworks(full_text),
        "if_need_ai_skill":     extract_if_need_ai_skill(full_text),
        "if_wfh":               extract_if_wfh(full_text),
    }
