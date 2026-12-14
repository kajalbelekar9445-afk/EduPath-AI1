from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


career_data = {
    "Python Developer": "python programming coding software development problem solving",
    "Java Developer": "java programming object oriented coding software development",
    "Web Developer": "html css javascript frontend backend website development",
    "Data Scientist": "python statistics mathematics data analysis machine learning",
    "Data Analyst": "sql excel python data analysis statistics power bi",
    "AI Engineer": "python artificial intelligence machine learning deep learning mathematics",
    "Cybersecurity Analyst": "networking security computers linux risk analysis",
    "Cloud Engineer": "cloud computing aws networking linux deployment",
    "UI UX Designer": "design creativity user interface user experience figma",
    "Digital Marketing": "communication marketing social media content creativity"
}


career_names = list(career_data.keys())

career_descriptions = list(career_data.values())


vectorizer = TfidfVectorizer()

career_vectors = vectorizer.fit_transform(career_descriptions)


def recommend_careers(interests, skills, goal):

    student_profile = interests + " " + skills + " " + goal

    student_vector = vectorizer.transform([student_profile])

    similarity_scores = cosine_similarity(
        student_vector,
        career_vectors
    )[0]

    ranked_careers = similarity_scores.argsort()[::-1]

    recommendations = []

    for index in ranked_careers[:3]:

        recommendations.append({
            "career": career_names[index],
            "score": round(float(similarity_scores[index]) * 100, 2)
        })

    return recommendations