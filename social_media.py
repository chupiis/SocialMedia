import json
import hashlib
import os

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

class Comment:
    def __init__(self, author, content):
        self.author = author
        self.content = content

    def to_dict(self):
        return {
            "author": self.author,
            "content": self.content
        }
    
    @staticmethod
    def from_dict(data):
        return Comment(data["author"], data["content"])
    
    def __str__(self):
        return f"{self.author}: {self.content}"
    
class Post:
    def __init__(self, author, content, likes = 0, comments = None):
        self.author = author
        self.content = content
        self.likes = likes
        self.comments = comments if comments else []

    def like(self):
        self.likes += 1

    def add_comment(self, comment):
        self.comments.append(comment)

    def display(self):
        print("--- Post ---")
        print(f"Author: {self.author}")
        print(f"Content: {self.content}")
        print(f"Likes: {self.likes}")
        print(f"Comments:")
        if not self.comments:
            print(" no comments")
        else:
            for c in self.comments:
                print(" *", c)
        print("------------")

    def to_dict(self):
        return {
            "author": self.author,
            "content": self.content,
            "likes": self.likes,
            "comments": [c.to_dict() for c in self.comments]
        }
    
    @staticmethod
    def from_dict(data):
        comments = [Comment.from_dict(c) for c in data.get("comments", [])]
        return Post(data["author"], data["content"], data["likes"], comments)
    
class User:
    def __init__(self, username, password_hash, posts = None):
        self.username = username
        self.password_hash = password_hash
        self.posts = posts if posts else []

    def add_post(self, content):
        post = Post(self.username, content)
        self.posts.append(post)
        print("Post added")

    def show_profile(self):
        print(f"=== Profile: {self.username} ===")
        if not self.posts:
            print ("No posts")
        else:
            for i, p in enumerate(self.posts):
                print(f"[{i}] {p.content} {p.likes} likes")
        print("====================")

    def check_password(self, password):
        return self.password_hash == hash_password(password)
    
    def to_dict(self):
        return {
            "username": self.username,
            "password_hash": self.password_hash,
            "posts": [p.to_dict() for p in self.posts]
        }
    
    @staticmethod
    def from_dict(data):
        posts = [Post.from_dict(p) for p in data["posts"]]
        return User(data["username"], data["password_hash"], posts)
    
    def change_username(self, new_username):
        self.username = new_username

    def change_password(self, old_password, new_password):
        if not self.check_password(old_password):
            return False
        self.password_hash = hash_password(new_password)
        return True
    
class SocialNetwork:
    DATA_FILE = "data.json"

    def __init__(self):
        self.users = []
        self.load()

    def register(self, username, password):
        if self.find_user(username):
            print("Alredy excist")
            return None
        user = User(username, hash_password(password))
        self.users.append(user)
        print("Account created")
        self.save()
        return user
    
    def login(self, username, password):
        user = self.find_user(username)
        if not user:
            print("No such user found")
            return None
        if not user.check_password(password):
            print("Bad password")
            return None
        print("Logged in")
        return user
    
    def find_user(self, username):
        for user in self.users:
            if user.username == username:
                return user
        return None
    
    def show_all_posts(self):
        print("=== All posts on the web ===")
        for user in self.users:
            for post in user.posts:
                post.display()
        print("============================")

    def save(self):
        data = {
            "users": [u.to_dict() for u in self.users]
        }
        with open(self.DATA_FILE, "w", encoding = "utf-8") as f:
            json.dump(data, f, indent = 4, ensure_ascii = False)

    def load(self):
        if not os.path.exists(self.DATA_FILE):
            return
        with open(self.DATA_FILE, "r", encoding = "utf-8") as f:
            data = json.load(f)
        self.users = [User.from_dict(u) for u in data.get("users", [])]

    def update_username_everywhere(self, old, new):
        for user in self.users:
            for post in user.posts:
                if post.author == old:
                    post.author = new
                for comment in post.comments:
                    if comment.author == old:
                        comment.author = new

def main():
    network = SocialNetwork()
    current_user = None

    while True:
        print("--- Menu ---")
        print("1: Register")
        print("2: Login")
        print("3: Add post")
        print("4: View my profile")
        print("5: View all posts")
        print("6: Like this post")
        print("7: Comment on this post")
        print("8: Edit profile")
        print("0: Exit")

        choice = input("Select an option: ")

        if choice == "0":
            network.save()
            print("Data saved. See you soon")
            break

        elif choice == "1":
            username = input("Username: ")
            password = input("Password: ")
            current_user = network.register(username, password)

        elif choice == "2":
            username = input("Username: ")
            password = input("Password: ")
            current_user = network.login(username, password)

        elif choice == "3":
            if not current_user:
                print("You must be looged in")
                continue
            content = input("Post content: ")
            current_user.add_post(content)
            network.save()

        elif choice == "4":
            if not current_user:
                print("You must be looged in")
                continue
            current_user.show_profile()

        elif choice == "5":
            network.show_all_posts()

        elif choice == "6":
            author = input("Enter the author of the post: ")
            user = network.find_user(author)
            if not user or not user.posts:
                print("No posts found")
                continue
            for i, post in enumerate(user.posts):
                print(f"[{i}] {post.content}")

            nr = int(input("Post number: "))
            user.posts[nr].like()
            print("Post liked")
            network.save()

        elif choice == "7":
            if not current_user:
                print("You must be looged in")
                continue

            author = input("Enter the author of the post: ")
            user = network.find_user(author)
            if not user or not user.posts:
                print("No posts found")
                continue

            for i, post in enumerate(user.posts):
                print(f"[{i}] {post.content}")

            nr = int(input("Post number: "))
            text = input("Comment content: ")
            user.posts[nr].add_comment(Comment(current_user.username, text))

            print("Comment added")
            network.save()

        elif choice == "8":
            if not current_user:
                print("You must be looged in")
                continue

            print("--- Editing profile ---")
            print("1: Change username")
            print("2: Change password")
            print("0: Go back")

            opt = input("Select an option: ")

            if opt == "1":
                old_name = current_user.username
                new_name = input("New username: ")

                if network.find_user(new_name):
                    print("This user alredy exists")

                current_user.change_username(new_name)
                network.update_username_everywhere(old_name, new_name)
                print("Username changed")
                network.save()

            elif opt == "2":
                old_pass = input("Old password: ")
                new_pass = input("New password: ")

                if current_user.change_password(old_pass, new_pass):
                    print("Password changed")
                    network.save()
                else:
                    print("Incorrect old password")

            elif opt == "0":
                continue

            else: 
                print("There is no such option")

        else:
            print("There is no such option")

if __name__ == "__main__":
    main()
