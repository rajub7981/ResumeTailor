"""Skill dictionary used for both resumes and job descriptions.
Each entry is  'Display name|alias|alias'. Aliases are matched as whole words."""
import re

_RAW = """
Python
Java
JavaScript|js|ecmascript
TypeScript
C++|cpp
C#|c sharp
C programming|c language|programming in c
R programming|r language|rstudio
Go|golang
PHP
Kotlin
Swift
HTML|html5
CSS|css3
SQL
React|react.js|reactjs
Angular|angularjs
Vue.js|vue|vuejs
Node.js|nodejs|node js
Express.js|expressjs|express js
Next.js|nextjs
Django
Flask
FastAPI
Spring Boot|springboot
.NET|dotnet|asp.net
Bootstrap
Tailwind CSS|tailwind
jQuery
Redux
Vite
REST API|rest apis|restful api|restful apis|restful|restful services
GraphQL
Microservices|microservice
MySQL
PostgreSQL|postgres
MongoDB|mongo db
SQLite
Oracle
Redis
Firebase
AWS|amazon web services
Azure|microsoft azure
Google Cloud|gcp|google cloud platform
Docker
Kubernetes|k8s
Jenkins
CI/CD|ci cd|continuous integration
Terraform
Linux
Git
GitHub
GitLab
Jira
Postman
Selenium
JUnit
PyTest
Unit testing|unit tests
Manual testing
Automation testing|test automation
Machine Learning|ml
Deep Learning
Natural Language Processing|nlp
Computer Vision
Generative AI|genai|gen ai
LLM|llms|large language models
Prompt Engineering
Data Science
Data Analysis|data analytics
Data Structures|data structures and algorithms|dsa
Algorithms
OOP|object oriented programming|object-oriented programming|oops
DBMS|database management
Operating Systems
Computer Networks|networking
Statistics
TensorFlow
PyTorch
Keras
scikit-learn|sklearn|scikit learn
Pandas
NumPy
Matplotlib
OpenCV
NLTK
spaCy
Power BI|powerbi
Tableau
Excel|microsoft excel|ms excel
Hadoop
Spark|apache spark|pyspark
Kafka
ETL
Figma
UI/UX|ui ux|ux design|ui design
Android
iOS
Flutter
React Native
Agile|scrum
SDLC|software development life cycle
Cybersecurity|cyber security
Cloud Computing
Communication|communication skills
Teamwork|team work|collaboration
Problem Solving|problem-solving
Leadership
Time Management
"""

SKILLS = {}
for _line in _RAW.strip().splitlines():
    _names = _line.split("|")
    SKILLS[_names[0]] = [_n.lower() for _n in _names]


def _pattern(alias):
    return re.compile(r"(?<![A-Za-z0-9+#])" + re.escape(alias).replace(r"\ ", r"[\s\-]+") + r"(?![A-Za-z0-9+#])", re.I)


_PATTERNS = {name: [_pattern(a) for a in aliases] for name, aliases in SKILLS.items()}
# "Go" and "Swift" are ordinary words, so only the capitalised form in a list counts.
_PATTERNS["Go"] = [_pattern("golang"), re.compile(r"(?:(?<=, )|(?<=: ))Go(?=\s*(?:,|\.|$))", re.M)]


def find_skills(text):
    """Return the display names of all skills mentioned in text, in dictionary order."""
    return [name for name, patterns in _PATTERNS.items() if any(p.search(text) for p in patterns)]


def skill_terms(name):
    return SKILLS.get(name, [name.lower()])
