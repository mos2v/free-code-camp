from fastapi import FastAPI, status, Response, HTTPException
from fastapi.params import Body
from pydantic import BaseModel
from typing import Optional
from random import randrange
import psycopg
from psycopg.rows import dict_row
import time
app = FastAPI()

class Post(BaseModel):
    title: str
    content: str
    published: bool = True

while True:
    try:
        conn = psycopg.connect(host='localhost', dbname='fastapi', user='mos2v', row_factory=dict_row, password='chosen')
        cursor = conn.cursor()
        print("Databse connection was successful")
        break
    except Exception as error:
        print("Connection to database failed")
        print("Error: ", error)
        time.sleep(2)


my_posts = [{"title": "title of post 1", "content": "content of post 1", "id": 1}, 
            {"title": "my fav food", "content": "steak and kebab", "id": 2}]

def find_post(id: int):
    return [post for post in my_posts if post['id'] == id]

def find_post_index(id):
    for ind, post in enumerate(my_posts):
        if post['id'] == id:
            return ind

@app.get("/")
def root():
    return {"message": "welcome daddys"}

@app.get("/posts")
def get_posts():
    return {"data": my_posts}

@app.post("/posts",  status_code = status.HTTP_201_CREATED)
def create_post(post: Post):
    post_dict = post.model_dump()
    post_dict['id'] = randrange(0, 10000000)
    print(post_dict)
    my_posts.append(post_dict)
    return{"data": post_dict}


@app.get("/posts/{id}")
def get_post(id: int):
    post = find_post(id)
    print(post)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id: {id} was not found")   
    return {"post_detail": post}


# @app.get("/posts/latest")
# def get_latest_post():
#     post = my_posts[len(my_posts) - 1]
#     return {"latest post": post}

@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int):
    ind = find_post_index(id)
    if ind is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id {id} does not exist")
    my_posts.pop(ind)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@app.put("/posts/{id}")
def update_post(id: int, post: Post):
    print(post)
    ind = find_post_index(id)
    if ind is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id {id} does not exist")
    post_dict = post.model_dump()
    post_dict['id'] = id
    my_posts[ind]  = post_dict    
    return {"message": post_dict}