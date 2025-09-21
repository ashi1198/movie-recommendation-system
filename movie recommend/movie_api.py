#!/usr/bin/env python
# coding: utf-8

# In[1]:


from flask import Flask, request, jsonify, render_template
import joblib  # For loading preprocessed data
import requests  # For making requests to TMDb API

app = Flask(__name__)

# TMDb API key (use the key you provided)
TMDB_API_KEY = "cc9f36e9bbf4c8ad1ed64586fc6dab88"
TMDB_BASE_URL = "https://api.themoviedb.org/3"

# Load precomputed data
new_df = joblib.load("movie_data.pkl")
similarity = joblib.load("similarity_matrix.pkl")

# Function to get the movie poster URL from TMDb API
def get_movie_poster(movie_title):
    search_url = f"{TMDB_BASE_URL}/search/movie?api_key={TMDB_API_KEY}&query={movie_title}"
    response = requests.get(search_url)
    if response.status_code == 200:
        data = response.json()
        if data["results"]:
            poster_path = data["results"][0].get("poster_path")
            if poster_path:
                return f"https://image.tmdb.org/t/p/w500{poster_path}"
    # If no poster found, return a default image or an empty string
    return ""  # Returning empty string when poster is not found

# Recommendation function
def recommend(movie):
    # Fetch movie index from the DataFrame
    try:
        mov_ind = new_df[new_df['title'] == movie].index[0]
    except IndexError:
        return []  # Return empty list if movie not found
    distances = similarity[mov_ind]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:10]
    recommended_movies = [new_df.iloc[i[0]].title for i in movies_list]
    return recommended_movies

# Home route - displays the movie selection page
@app.route('/')
def home():
    return render_template('index.html', movies=new_df['title'].tolist())

# Recommendation route - returns movie recommendations and poster URLs
@app.route('/recommend', methods=['POST'])
def recommend_movies():
    request_data = request.get_json()
    movie_name = request_data.get('movie')

    recommendations = recommend(movie_name)
    if recommendations:
        movie_posters = []
        for movie in recommendations:
            poster_url = get_movie_poster(movie)
            # Append the movie name and poster URL (even if empty)
            movie_posters.append({"title": movie, "poster_url": poster_url or "https://via.placeholder.com/200x300?text=No+Image"})

        return jsonify({"movie": movie_name, "recommendations": movie_posters})
    else:
        return jsonify({"error": "Movie not found"}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)


# In[ ]:




