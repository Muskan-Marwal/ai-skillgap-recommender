import os
import json
import re
from typing import Dict, List, Set, Optional, Tuple
import networkx as nx

class ESCOSkillGraph:
    """
    ESCO (European Skills, Competences, Qualifications and Occupations) taxonomy
    and relationship graph with local caching, normalization, and graph distance calculation.
    """
    def __init__(self, cache_path: Optional[str] = None):
        self.cache_path = cache_path or "esco_skills_cache.json"
        self.graph = nx.Graph()
        self.skills_data: Dict[str, Dict] = {}
        self.alias_map: Dict[str, str] = {}
        self._load_or_build_taxonomy()

    def _load_or_build_taxonomy(self):
        if os.path.exists(self.cache_path):
            try:
                with open(self.cache_path, "r", encoding="utf-8") as f:
                    cached = json.load(f)
                    self.skills_data = cached.get("skills", {})
            except Exception as e:
                print(f"[ESCO] Cache read error: {e}. Rebuilding...")
                self._build_default_taxonomy()
        else:
            self._build_default_taxonomy()

        # Merge new curated skills
        self._merge_curated_skills()
        self._populate_graph_and_aliases()

    def _merge_curated_skills(self):
        """Ensures all standard tech and leadership skills are present in the taxonomy."""
        curated_skills = [
            # Leadership, Management & Strategy (Module E)
            {"name": "Strategic Planning", "category": "Leadership & Strategy", "aliases": ["strategic planning", "strategy", "business strategy", "corporate strategy", "long-term planning", "strategic vision"], "related": ["Team Leadership", "Stakeholder Management", "OKR / KPI Setting", "P&L Management"]},
            {"name": "Stakeholder Management", "category": "Leadership & Strategy", "aliases": ["stakeholder management", "stakeholder engagement", "client management", "executive communication", "stakeholder relations"], "related": ["Communication", "Strategic Planning", "Cross-Functional Collaboration"]},
            {"name": "Team Leadership", "category": "Leadership & Strategy", "aliases": ["team leadership", "people management", "engineering management", "leading teams", "team management", "mentoring", "headcount planning"], "related": ["Strategic Planning", "Communication", "Cross-Functional Collaboration"]},
            {"name": "Communication", "category": "Leadership & Strategy", "aliases": ["communication", "verbal communication", "written communication", "presentation skills", "interpersonal skills", "executive communication"], "related": ["Stakeholder Management", "Team Leadership", "Cross-Functional Collaboration"]},
            {"name": "P&L Management", "category": "Leadership & Strategy", "aliases": ["p&l", "profit and loss", "p&l ownership", "budget management", "financial planning", "budgeting", "financial acumen"], "related": ["Strategic Planning", "OKR / KPI Setting"]},
            {"name": "Product Strategy", "category": "Product & Business", "aliases": ["product strategy", "product vision", "roadmap planning", "product roadmap", "market analysis", "product discovery"], "related": ["Strategic Planning", "Agile Methodologies", "Stakeholder Management"]},
            {"name": "Cross-Functional Collaboration", "category": "Leadership & Strategy", "aliases": ["cross-functional collaboration", "cross functional", "cross-functional teams", "collaboration", "interdisciplinary alignment"], "related": ["Communication", "Stakeholder Management", "Team Leadership"]},
            {"name": "OKR / KPI Setting", "category": "Leadership & Strategy", "aliases": ["okrs", "kpis", "goal setting", "performance metrics", "okr planning", "metric tracking"], "related": ["Strategic Planning", "P&L Management"]},
        ]
        for s in curated_skills:
            if s["name"] not in self.skills_data:
                self.skills_data[s["name"]] = s

    def _build_default_taxonomy(self):
        """Builds a rich, domain-comprehensive tech & business ESCO-aligned dataset."""
        curated_skills = [
            # Leadership, Management & Strategy (Module E)
            {"name": "Strategic Planning", "category": "Leadership & Strategy", "aliases": ["strategic planning", "strategy", "business strategy", "corporate strategy", "long-term planning", "strategic vision"], "related": ["Team Leadership", "Stakeholder Management", "OKR / KPI Setting", "P&L Management"]},
            {"name": "Stakeholder Management", "category": "Leadership & Strategy", "aliases": ["stakeholder management", "stakeholder engagement", "client management", "executive communication", "stakeholder relations"], "related": ["Communication", "Strategic Planning", "Cross-Functional Collaboration"]},
            {"name": "Team Leadership", "category": "Leadership & Strategy", "aliases": ["team leadership", "people management", "engineering management", "leading teams", "team management", "mentoring", "headcount planning"], "related": ["Strategic Planning", "Communication", "Cross-Functional Collaboration"]},
            {"name": "Communication", "category": "Leadership & Strategy", "aliases": ["communication", "verbal communication", "written communication", "presentation skills", "interpersonal skills", "executive communication"], "related": ["Stakeholder Management", "Team Leadership", "Cross-Functional Collaboration"]},
            {"name": "P&L Management", "category": "Leadership & Strategy", "aliases": ["p&l", "profit and loss", "p&l ownership", "budget management", "financial planning", "budgeting", "financial acumen"], "related": ["Strategic Planning", "OKR / KPI Setting"]},
            {"name": "Product Strategy", "category": "Product & Business", "aliases": ["product strategy", "product vision", "roadmap planning", "product roadmap", "market analysis", "product discovery"], "related": ["Strategic Planning", "Agile Methodologies", "Stakeholder Management"]},
            {"name": "Cross-Functional Collaboration", "category": "Leadership & Strategy", "aliases": ["cross-functional collaboration", "cross functional", "cross-functional teams", "collaboration", "interdisciplinary alignment"], "related": ["Communication", "Stakeholder Management", "Team Leadership"]},
            {"name": "OKR / KPI Setting", "category": "Leadership & Strategy", "aliases": ["okrs", "kpis", "goal setting", "performance metrics", "okr planning", "metric tracking"], "related": ["Strategic Planning", "P&L Management"]},

            # Programming Languages
            {"name": "Python", "category": "Programming Languages", "aliases": ["python", "python3", "py"], "related": ["Django", "FastAPI", "Flask", "Pandas", "PyTorch", "Data Science", "Backend Development"]},
            {"name": "JavaScript", "category": "Programming Languages", "aliases": ["js", "es6", "vanilla js", "ecmascript"], "related": ["TypeScript", "Node.js", "React", "Vue.js", "Frontend Development"]},
            {"name": "TypeScript", "category": "Programming Languages", "aliases": ["ts", "typescript"], "related": ["JavaScript", "React", "Next.js", "Node.js", "Angular"]},
            {"name": "Java", "category": "Programming Languages", "aliases": ["java", "jdk", "jvm"], "related": ["Spring Boot", "Kotlin", "Microservices", "Backend Development"]},
            {"name": "C++", "category": "Programming Languages", "aliases": ["cpp", "c plus plus", "c++17", "c++20"], "related": ["C", "C#", "Embedded Systems", "System Architecture"]},
            {"name": "C#", "category": "Programming Languages", "aliases": ["csharp", "c#", ".net", "dotnet"], "related": ["ASP.NET", ".NET Core", "Backend Development"]},
            {"name": "Go", "category": "Programming Languages", "aliases": ["golang", "go lang"], "related": ["Kubernetes", "Docker", "Microservices", "Backend Development", "gRPC"]},
            {"name": "Rust", "category": "Programming Languages", "aliases": ["rust-lang", "rust"], "related": ["C++", "WebAssembly", "Systems Programming"]},
            {"name": "SQL", "category": "Databases", "aliases": ["structured query language", "tsql", "plsql"], "related": ["PostgreSQL", "MySQL", "Database Design", "Data Analytics"]},
            {"name": "HTML/CSS", "category": "Frontend Development", "aliases": ["html", "css", "html5", "css3", "sass", "scss"], "related": ["Tailwind CSS", "Responsive Design", "Frontend Development"]},

            # Frontend Frameworks & Libraries
            {"name": "React", "category": "Frontend Frameworks", "aliases": ["reactjs", "react.js", "react native"], "related": ["Next.js", "Redux", "TypeScript", "JavaScript", "Frontend Development", "State Management"]},
            {"name": "Next.js", "category": "Frontend Frameworks", "aliases": ["nextjs", "next.js", "next 14", "next 15"], "related": ["React", "TypeScript", "Server-Side Rendering", "Tailwind CSS"]},
            {"name": "Vue.js", "category": "Frontend Frameworks", "aliases": ["vue", "vuejs", "vue 3", "nuxt", "nuxtjs"], "related": ["JavaScript", "TypeScript", "Frontend Development"]},
            {"name": "Angular", "category": "Frontend Frameworks", "aliases": ["angular", "angularjs", "angular 2+"], "related": ["TypeScript", "RxJS", "Frontend Development"]},
            {"name": "Tailwind CSS", "category": "Frontend Frameworks", "aliases": ["tailwind", "tailwindcss"], "related": ["HTML/CSS", "Responsive Design", "React", "Next.js"]},
            {"name": "State Management", "category": "Frontend Development", "aliases": ["redux", "zustand", "mobx", "recoil", "pinia"], "related": ["React", "Vue.js", "Frontend Development"]},

            # Backend & APIs
            {"name": "FastAPI", "category": "Backend Frameworks", "aliases": ["fastapi", "fast-api"], "related": ["Python", "REST API", "Pydantic", "Backend Development", "Microservices"]},
            {"name": "Node.js", "category": "Backend Frameworks", "aliases": ["nodejs", "node"], "related": ["Express.js", "NestJS", "JavaScript", "TypeScript", "REST API"]},
            {"name": "Express.js", "category": "Backend Frameworks", "aliases": ["express", "expressjs"], "related": ["Node.js", "REST API", "Backend Development"]},
            {"name": "Django", "category": "Backend Frameworks", "aliases": ["django", "django rest framework", "drf"], "related": ["Python", "PostgreSQL", "REST API", "Backend Development"]},
            {"name": "Flask", "category": "Backend Frameworks", "aliases": ["flask"], "related": ["Python", "REST API", "Backend Development"]},
            {"name": "Spring Boot", "category": "Backend Frameworks", "aliases": ["springboot", "spring-boot", "spring framework"], "related": ["Java", "Microservices", "REST API", "Backend Development"]},
            {"name": "REST API", "category": "Architecture & APIs", "aliases": ["restful api", "rest", "web apis", "restful services"], "related": ["Backend Development", "FastAPI", "Express.js", "API Design", "gRPC"]},
            {"name": "GraphQL", "category": "Architecture & APIs", "aliases": ["graphql", "apollo graphql"], "related": ["REST API", "API Design", "Node.js", "React"]},
            {"name": "gRPC", "category": "Architecture & APIs", "aliases": ["grpc", "protocol buffers", "protobuf"], "related": ["Microservices", "Go", "Backend Development"]},
            {"name": "Microservices", "category": "Architecture & APIs", "aliases": ["microservice architecture", "distributed systems"], "related": ["Docker", "Kubernetes", "Kafka", "REST API", "gRPC"]},

            # Databases & Storage
            {"name": "PostgreSQL", "category": "Databases", "aliases": ["postgres", "postgresql", "psql"], "related": ["SQL", "Relational Databases", "Database Optimization", "Backend Development"]},
            {"name": "MySQL", "category": "Databases", "aliases": ["mysql", "mariadb"], "related": ["SQL", "Relational Databases", "Database Optimization"]},
            {"name": "MongoDB", "category": "Databases", "aliases": ["mongo", "mongodb", "nosql database"], "related": ["NoSQL", "Document Databases", "Node.js"]},
            {"name": "Redis", "category": "Databases", "aliases": ["redis", "caching", "in-memory database"], "related": ["Caching", "Performance Optimization", "Backend Development"]},
            {"name": "Elasticsearch", "category": "Databases", "aliases": ["elastic search", "opensearch", "elk"], "related": ["Search Engines", "Log Aggregation", "NoSQL"]},
            {"name": "Database Design", "category": "Databases", "aliases": ["data modeling", "schema design", "db schema"], "related": ["SQL", "PostgreSQL", "Relational Databases"]},

            # Cloud & DevOps
            {"name": "Docker", "category": "Cloud & DevOps", "aliases": ["containerization", "docker containers", "dockerfile"], "related": ["Kubernetes", "CI/CD", "DevOps", "Microservices"]},
            {"name": "Kubernetes", "category": "Cloud & DevOps", "aliases": ["k8s", "k8s cluster", "helm"], "related": ["Docker", "Cloud Infrastructure", "DevOps", "Microservices"]},
            {"name": "AWS", "category": "Cloud & DevOps", "aliases": ["amazon web services", "aws ec2", "aws s3", "aws lambda", "cloud computing"], "related": ["Cloud Infrastructure", "Docker", "Kubernetes", "DevOps", "Terraform"]},
            {"name": "Google Cloud", "category": "Cloud & DevOps", "aliases": ["gcp", "google cloud platform", "bigquery"], "related": ["Cloud Infrastructure", "AWS", "Kubernetes", "DevOps"]},
            {"name": "Azure", "category": "Cloud & DevOps", "aliases": ["microsoft azure", "azure cloud"], "related": ["Cloud Infrastructure", "AWS", "DevOps"]},
            {"name": "CI/CD", "category": "Cloud & DevOps", "aliases": ["continuous integration", "continuous deployment", "github actions", "gitlab ci", "jenkins"], "related": ["DevOps", "Docker", "Git", "Automated Testing"]},
            {"name": "Terraform", "category": "Cloud & DevOps", "aliases": ["iac", "infrastructure as code"], "related": ["AWS", "Cloud Infrastructure", "DevOps"]},
            {"name": "Git", "category": "Developer Tools", "aliases": ["github", "gitlab", "version control", "git flow"], "related": ["CI/CD", "Software Engineering"]},
            {"name": "Linux", "category": "Operating Systems & Tools", "aliases": ["unix", "bash", "shell scripting", "ubuntu"], "related": ["DevOps", "Docker", "Cloud Infrastructure"]},

            # AI, Machine Learning & Data Science
            {"name": "Machine Learning", "category": "AI & Machine Learning", "aliases": ["ml", "applied ml", "machine learning algorithms"], "related": ["Data Science", "Python", "Deep Learning", "Scikit-Learn", "PyTorch"]},
            {"name": "Deep Learning", "category": "AI & Machine Learning", "aliases": ["neural networks", "dl"], "related": ["PyTorch", "TensorFlow", "Machine Learning", "Computer Vision", "NLP"]},
            {"name": "PyTorch", "category": "AI & Machine Learning", "aliases": ["torch", "pytorch"], "related": ["Deep Learning", "Machine Learning", "Python", "NLP"]},
            {"name": "TensorFlow", "category": "AI & Machine Learning", "aliases": ["tf", "keras"], "related": ["Deep Learning", "Machine Learning", "Python"]},
            {"name": "Natural Language Processing", "category": "AI & Machine Learning", "aliases": ["nlp", "text processing", "llm", "large language models", "generative ai"], "related": ["Machine Learning", "Deep Learning", "PyTorch", "Transformers", "spaCy"]},
            {"name": "Data Science", "category": "Data & Analytics", "aliases": ["data analytics", "statistical modeling"], "related": ["Python", "Pandas", "NumPy", "SQL", "Machine Learning"]},
            {"name": "Pandas", "category": "Data & Analytics", "aliases": ["pandas dataframe", "pandas data analysis"], "related": ["Python", "NumPy", "Data Science", "Data Cleaning"]},
            {"name": "Vector Databases", "category": "AI & Machine Learning", "aliases": ["chromadb", "pinecone", "qdrant", "weaviate", "embeddings"], "related": ["Generative AI", "Natural Language Processing", "Python"]},

            # Testing & Quality Assurance
            {"name": "Automated Testing", "category": "Quality Assurance", "aliases": ["unit testing", "integration testing", "e2e testing", "pytest", "jest", "cypress", "playwright"], "related": ["Software Engineering", "CI/CD", "Python", "JavaScript"]},
            {"name": "Test-Driven Development", "category": "Quality Assurance", "aliases": ["tdd", "unit tests"], "related": ["Automated Testing", "Software Engineering"]},

            # System Design & Architecture
            {"name": "System Architecture", "category": "Software Architecture", "aliases": ["system design", "software architecture", "scalability", "high availability"], "related": ["Microservices", "Cloud Infrastructure", "Database Optimization", "Distributed Systems"]},
            {"name": "Agile Methodologies", "category": "Methodologies", "aliases": ["agile", "scrum", "kanban", "sprint planning"], "related": ["Product Management", "Software Engineering"]},
        ]

        self.skills_data = {s["name"]: s for s in curated_skills}
        self._save_cache()

    def _save_cache(self):
        try:
            with open(self.cache_path, "w", encoding="utf-8") as f:
                json.dump({"skills": self.skills_data}, f, indent=2)
        except Exception as e:
            print(f"[ESCO] Failed to write cache: {e}")

    def _populate_graph_and_aliases(self):
        self.graph.clear()
        self.alias_map.clear()

        for name, data in self.skills_data.items():
            self.graph.add_node(name, category=data.get("category", "General"))
            
            # Map canonical lowercase
            self.alias_map[name.lower()] = name
            
            # Map aliases
            for alias in data.get("aliases", []):
                self.alias_map[alias.lower()] = name

            # Add edges for related skills
            for rel in data.get("related", []):
                if rel in self.skills_data:
                    self.graph.add_edge(name, rel, weight=1.0)
                else:
                    self.graph.add_node(rel, category="General")
                    self.graph.add_edge(name, rel, weight=1.0)
                    self.alias_map[rel.lower()] = rel

    def normalize_skill(self, skill_text: str) -> Optional[str]:
        """Normalizes any candidate or job skill text to its ESCO canonical name."""
        cleaned = re.sub(r"[^\w\s\+\#\./\-]", "", skill_text.strip().lower())
        if not cleaned:
            return None

        # Direct alias check
        if cleaned in self.alias_map:
            return self.alias_map[cleaned]

        # Substring / token matching
        for alias, canonical in self.alias_map.items():
            if alias == cleaned or (len(alias) > 3 and alias in cleaned):
                return canonical

        # If not found in known graph, return title-cased normalized token
        clean_title = " ".join(word.capitalize() for word in cleaned.split())
        return clean_title

    def get_related_skills(self, skill_name: str, max_depth: int = 2) -> List[str]:
        canonical = self.normalize_skill(skill_name)
        if not canonical or canonical not in self.graph:
            return []
        
        related = []
        try:
            lengths = nx.single_source_shortest_path_length(self.graph, canonical, cutoff=max_depth)
            for node, dist in lengths.items():
                if node != canonical:
                    related.append(node)
        except Exception:
            pass
        return related

    def calculate_skill_similarity(self, candidate_skill: str, target_skill: str) -> float:
        """Returns 1.0 for exact match, 0.7 for direct graph neighbor, 0.4 for 2-hop, 0.0 otherwise."""
        c_norm = self.normalize_skill(candidate_skill)
        t_norm = self.normalize_skill(target_skill)

        if not c_norm or not t_norm:
            return 0.0
        if c_norm.lower() == t_norm.lower():
            return 1.0

        if c_norm in self.graph and t_norm in self.graph:
            if nx.has_path(self.graph, c_norm, t_norm):
                dist = nx.shortest_path_length(self.graph, c_norm, t_norm)
                if dist == 1:
                    return 0.75
                elif dist == 2:
                    return 0.45
        return 0.0

esco_graph = ESCOSkillGraph()
