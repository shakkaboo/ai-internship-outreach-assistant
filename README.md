# AI Internship & Research Outreach Assistant

An AI-powered internship and research outreach management system that helps students find verified internship opportunities, discover relevant professors, analyze eligibility, generate personalized outreach drafts, prevent duplicate contacts, and build an ATS-friendly skill improvement roadmap.

## 🚀 Features

- Resume upload and AI-based profile extraction
- Verified internship search from trusted sources
- Professor and research lab discovery
- Eligibility analysis for internships and professor outreach
- Deadline, stipend, funding, and suitability checking
- ATS-friendly skill recommendation system
- Skill enhancement roadmap based on repeated requirements
- Duplicate URL, professor, and email prevention
- Personalized resume and email draft generation
- Contact registry and application pipeline tracking
- Local LLM support using Ollama
- SQLite database for storing opportunities, leads, contacts, and skills

## 🧠 Tech Stack

- Python
- Streamlit
- SQLite
- Tavily Search API
- Ollama Local LLM
- Pandas
- Requests
- BeautifulSoup
- dotenv

## 📂 Project Structure

```text
internship-resume-ai/
│
├── app.py
├── database.py
├── llm_provider.py
├── resume_parser.py
├── semantic_parser.py
├── opportunity_searcher.py
├── opportunity_extractor.py
├── opportunity_filter.py
├── professor_searcher.py
├── professor_extractor.py
├── application_generator.py
├── target_adapter.py
│
├── tabs/
│   ├── resume_tab.py
│   ├── internship_tab.py
│   ├── professor_tab.py
│   ├── application_tab.py
│   └── skill_tab.py
│
├── data/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md# AI Internship & Research Outreach Assistant

An AI-powered internship and research outreach management system that helps students find verified internship opportunities, discover relevant professors, analyze eligibility, generate personalized outreach drafts, prevent duplicate contacts, and build an ATS-friendly skill improvement roadmap.

## 🚀 Features

- Resume upload and AI-based profile extraction
- Verified internship search from trusted sources
- Professor and research lab discovery
- Eligibility analysis for internships and professor outreach
- Deadline, stipend, funding, and suitability checking
- ATS-friendly skill recommendation system
- Skill enhancement roadmap based on repeated requirements
- Duplicate URL, professor, and email prevention
- Personalized resume and email draft generation
- Contact registry and application pipeline tracking
- Local LLM support using Ollama
- SQLite database for storing opportunities, leads, contacts, and skills

## 🧠 Tech Stack

- Python
- Streamlit
- SQLite
- Tavily Search API
- Ollama Local LLM
- Pandas
- Requests
- BeautifulSoup
- dotenv

## 📂 Project Structure

```text
internship-resume-ai/
│
├── app.py
├── database.py
├── llm_provider.py
├── resume_parser.py
├── semantic_parser.py
├── opportunity_searcher.py
├── opportunity_extractor.py
├── opportunity_filter.py
├── professor_searcher.py
├── professor_extractor.py
├── application_generator.py
├── target_adapter.py
│
├── tabs/
│   ├── resume_tab.py
│   ├── internship_tab.py
│   ├── professor_tab.py
│   ├── application_tab.py
│   └── skill_tab.py
│
├── data/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md


⚙️ Setup Instructions
1. Clone the repository
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
2. Create virtual environment
python3 -m venv venv
source venv/bin/activate
3. Install dependencies
pip install -r requirements.txt
4. Create .env
cp .env.example .env

Update .env with your Tavily API key and Ollama settings.

Example:

LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2:3b
OLLAMA_BASE_URL=http://localhost:11434
TAVILY_API_KEY=your_key_here
5. Start Ollama

Make sure Ollama is running and the model is available:

ollama pull llama3.2:3b
ollama serve
6. Run the app
streamlit run app.py
🧩 Workflow
Upload resume
Extract structured student profile
Search internships from verified sources
Analyze deadline, eligibility, stipend, and skill gaps
Discover professors if direct internships are limited
Generate personalized resume and email drafts
Save application drafts to pipeline
Track contacts and prevent duplicate outreach
Improve skills using the Skill Enhancement tab
🔐 Security Notes
.env is ignored and should never be pushed to GitHub.
API keys must be stored locally.
SQLite database files are ignored to avoid pushing personal data.
Generated resumes, logs, and uploaded files are ignored.
📌 Future Improvements
DOCX/PDF resume export
Gmail draft integration
Dashboard analytics
Better UI cards and filters
CSV export for application tracking
Stronger JSON validation for local LLM outputs
👨‍💻 Author

Sujan A K
B.Tech Artificial Intelligence & Data Science
KCG College of Technology