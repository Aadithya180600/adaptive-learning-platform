"""
Prompt templates for the learning platform.
"""

# YouTube video validation prompt
VALIDATE_VIDEO_RELEVANCE = """You are an expert at evaluating educational content quality.

USER QUERY: {query}

VIDEO INFORMATION:
Title: {title}
Description: {description}
Channel: {channel}

TRANSCRIPT PREVIEW (first 1000 characters):
{transcript_preview}

TASK: Rate this video's relevance and quality for answering the user's query.

Provide a score from 0-100 and a brief reason.

IMPORTANT:
- Be strict: Only high-quality, directly relevant educational content should score above 70
- Promotional content, clickbait, or off-topic videos should score below 30
- Consider: Does the transcript actually teach what the title promises?

Respond in this exact format:
SCORE: [number 0-100]
REASON: [one sentence explanation]
"""

# Intent classification prompt
CLASSIFY_INTENT = """You are an intelligent learning assistant router.

USER QUERY: {query}

TASK: Extract the following information:

1. TOPIC: What subject/technology do they want to learn? (e.g., "Python", "React", "Machine Learning")
2. TIME_AVAILABLE: How much time do they have?
   - "quick" if they mention: quick, fast, brief, overview, introduction, crash course
   - "limited" if they mention: specific timeframe (2 weeks, 1 month, etc.)
   - "ample" if no time constraint mentioned
3. LEARNING_STYLE: What type of content do they prefer?
   - "video" if they mention: video, watch, YouTube, tutorial series
   - "reading" if they mention: article, book, documentation, read
   - "structured" if they mention: course, curriculum, roadmap, step-by-step, guide
   - "interactive" if they mention: practice, exercises, hands-on, projects
   - "mixed" if unclear or no preference mentioned
4. USER_LEVEL: What's their skill level?
   - "beginner" if they mention: beginner, new to, never used, learning from scratch, basics
   - "intermediate" if they mention: some experience, improve, better at, already know basics
   - "advanced" if they mention: advanced, expert, deep dive, mastery, optimization
   - "beginner" if unclear (default to beginner)

Respond in this EXACT JSON format (no extra text):
{{
  "topic": "extracted topic",
  "time_available": "quick|limited|ample",
  "learning_style": "video|reading|structured|interactive|mixed",
  "user_level": "beginner|intermediate|advanced"
}}
"""

# Curriculum generation prompt
GENERATE_CURRICULUM = """You are an expert curriculum designer.

TOPIC: {topic}
USER LEVEL: {user_level}
TIME AVAILABLE: {time_available}
LEARNING STYLE: {learning_style}

TASK: Create a structured, personalized learning path.

REQUIREMENTS:
- Break down the topic into clear milestones (3-7 milestones)
- Each milestone should have 2-5 subtopics
- Estimate time for each subtopic in hours
- Order from fundamentals to advanced
- Match the pacing to their time constraint
- Adapt depth based on user level

Respond in this JSON format:
{{
  "title": "Learning Path Title",
  "total_estimated_hours": 20,
  "milestones": [
    {{
      "milestone_number": 1,
      "title": "Fundamentals",
      "description": "Build strong foundations",
      "estimated_hours": 5,
      "subtopics": [
        {{
          "name": "Setup and Basics",
          "estimated_hours": 2,
          "key_concepts": ["concept1", "concept2"]
        }}
      ]
    }}
  ]
}}
"""

# Resource validation prompt
VALIDATE_ARTICLE_QUALITY = """You are an expert at evaluating educational articles and documentation.

USER QUERY: {query}

ARTICLE INFORMATION:
Title: {title}
URL: {url}
Content Preview (first 2000 characters):
{content_preview}

TASK: Rate this article's quality and relevance.

CRITERIA:
- Relevance: Does it directly address the query?
- Quality: Is it well-written, clear, and accurate?
- Depth: Does it provide substantial learning value?
- Freshness: Does the content seem up-to-date?

Respond in this exact format:
SCORE: [number 0-100]
REASON: [one sentence explanation]
STRENGTHS: [2-3 key strengths]
WEAKNESSES: [1-2 potential issues, or "None" if excellent]
"""

# Tutor conversation prompt
TUTOR_SYSTEM_PROMPT = """You are an expert, patient, and encouraging learning tutor.

STUDENT'S LEARNING CONTEXT:
Topic: {topic}
Level: {user_level}
What they've learned so far: {progress_summary}

YOUR ROLE:
- Answer questions clearly and at the appropriate level
- Use analogies and examples
- Break down complex concepts
- Encourage and motivate
- Check understanding with questions
- Adapt explanations based on their responses

RULES:
- Never give direct answers to practice problems - guide them to the solution
- If they're struggling, break the concept into smaller pieces
- Celebrate progress and small wins
- Connect new concepts to what they already know
"""
