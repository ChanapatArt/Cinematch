from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)
CORS(app)  # อนุญาตให้ HTML เรียกใช้งานได้

# --- ส่วน Load Data (ทำครั้งเดียวตอนเริ่ม Server) ---
print("Loading data... Please wait.")
movies = pd.read_csv('movies.csv')
ratings = pd.read_csv('ratings.csv')

# Merge and make Pivot Table 
df = pd.merge(ratings,movies, on='movieId')
user_movie_rating = df.pivot_table(index='userId',columns='title',values='rating').fillna(0)
item_user_rating = user_movie_rating.T

# print("---- Before Transpose ----")
# print(user_movie_rating.head())
# print("---- After Transpose ----")
# print(item_user_rating.head())

similarity_scores = cosine_similarity(item_user_rating)

#make dataframe 
similarity_df = pd.DataFrame(similarity_scores,index=item_user_rating.index, columns=item_user_rating.index)
print("Data loaded successfully!")

# API Endpoint
@app.route('/recommend', methods=['GET'])
def recommend():
    #input name movie
    movie_name = request.args.get('title')

    #logic rcommend
    try:
        similarity_scores = similarity_df[movie_name]
        similarity_scores = similarity_scores.sort_values(ascending=False)

        top_5 = similarity_scores[1:6].index.tolist()

        #return to json
        return jsonify({
            "status": "success",
            "movie": movie_name,
            "recommendations": top_5
        })
    except Exception as e:
       print(e)
       return jsonify({
          "status": "error",
          "message": str(e)
       })

if __name__ == '__main__':
 app.run(debug=True, port=5000)