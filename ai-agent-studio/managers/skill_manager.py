"""Real, file-backed skills the agent can learn at runtime.

Each skill is a real folder on disk with a SKILL.md file containing:
- Small frontmatter (name/description/uses)
- Free-form markdown instructions

Skills survive process restarts and can be matched against incoming messages
by keyword overlap.
"""
import os
import re
import shutil


class SkillManager:
    def __init__(self, skills_dir="skills"):
        self.skills_dir = skills_dir
        os.makedirs(self.skills_dir, exist_ok=True)

    def list_skills(self):
        skills = []
        if not os.path.isdir(self.skills_dir):
            return skills
        for slug in sorted(os.listdir(self.skills_dir)):
            path = os.path.join(self.skills_dir, slug, "SKILL.md")
            if os.path.isfile(path):
                meta, _ = self._read(path)
                skills.append({
                    "slug": slug,
                    "name": meta.get("name", slug),
                    "description": meta.get("description", ""),
                    "uses": self._split_uses(meta.get("uses", "")),
                })
        return skills

    def get_skill(self, name):
        path = self._path(name)
        if not os.path.isfile(path):
            return {"error": f"No skill named '{name}'"}
        meta, body = self._read(path)
        return {
            "slug": self._slugify(name),
            "name": meta.get("name", name),
            "description": meta.get("description", ""),
            "uses": self._split_uses(meta.get("uses", "")),
            "instructions": body,
        }

    _STOPWORDS = {
        "a", "an", "the", "of", "to", "is", "are", "was", "were", "be",
        "been", "in", "on", "at", "for", "and", "or", "but", "with",
        "about", "into", "over", "after", "before", "what", "when",
        "where", "who", "how", "why", "do", "does", "did", "can",
        "could", "would", "should", "will", "i", "you", "he", "she",
        "it", "we", "they", "me", "my", "your", "s", "t", "please",
    }

    def find_relevant(self, message):
        """Match skills by keyword overlap (stopword-filtered)."""
        words = self._keywords(message)
        if not words:
            return None
        best, best_score = None, 0
        for skill in self.list_skills():
            haystack = f"{skill['name']} {skill['description']}"
            skill_words = self._keywords(haystack)
            score = len(words & skill_words)
            if score > best_score:
                best, best_score = skill, score
        return best

    @classmethod
    def _keywords(cls, text):
        words = re.findall(r"[a-z0-9]+", text.lower())
        return {w for w in words if w not in cls._STOPWORDS and len(w) > 2}

    def create_skill(self, name, description, instructions, uses=None):
        name = (name or "").strip()
        slug = self._slugify(name)
        if not slug:
            return {"error": "Skill name must contain at least one letter or number"}
        if not (description or "").strip():
            return {"error": "Skill needs a description"}
        folder = os.path.join(self.skills_dir, slug)
        os.makedirs(folder, exist_ok=True)
        uses_line = ", ".join(uses or [])
        content = (
            "---\n"
            f"name: {name}\n"
            f"description: {description.strip()}\n"
            f"uses: {uses_line}\n"
            "---\n\n"
            f"{(instructions or description).strip()}\n"
        )
        with open(os.path.join(folder, "SKILL.md"), "w") as f:
            f.write(content)
        return {"created": True, "name": name, "slug": slug, "path": folder}

    def delete_skill(self, name):
        slug = self._slugify(name)
        folder = os.path.join(self.skills_dir, slug)
        if not os.path.isdir(folder):
            return {"error": f"No skill named '{name}'"}
        shutil.rmtree(folder)
        return {"deleted": True, "name": name}

    def _path(self, name):
        return os.path.join(self.skills_dir, self._slugify(name), "SKILL.md")

    @staticmethod
    def _split_uses(raw):
        return [t.strip() for t in raw.split(",") if t.strip()]

    @staticmethod
    def _slugify(name):
        return re.sub(r"[^a-z0-9]+", "-", (name or "").lower()).strip("-")

    @classmethod
    def _read(cls, path):
        with open(path, "r") as f:
            return cls._parse(f.read())

    @staticmethod
    def _parse(text):
        lines = text.splitlines()
        if lines and lines[0].strip() == "---":
            try:
                end = lines[1:].index("---") + 1
            except ValueError:
                end = None
            if end:
                meta = {}
                for line in lines[1:end]:
                    if ":" in line:
                        k, v = line.split(":", 1)
                        meta[k.strip()] = v.strip()
                body = "\n".join(lines[end + 1:]).strip()
                return meta, body
        return {}, text.strip()
