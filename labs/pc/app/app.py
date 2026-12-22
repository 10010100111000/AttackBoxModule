import datetime
import os
import secrets
import sqlite3
import threading
import time
from concurrent import futures

import grpc
import jwt
from grpc_reflection.v1alpha import reflection

import app_pb2
import app_pb2_grpc
from init_db import DB_PATH, init_db

JWT_SECRET = os.environ.get("PC_JWT_SECRET") or secrets.token_hex(32)
JWT_ALGO = "HS256"
DB_LOCK = threading.Lock()


def _get_conn() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH, check_same_thread=False)


class SimpleAppServicer(app_pb2_grpc.SimpleAppServicer):
    def RegisterUser(self, request, context):
        username = (request.username or "").strip()
        password = request.password or ""
        if not username or not password:
            return app_pb2.RegisterUserResponse(
                message="Username and password are required."
            )
        with DB_LOCK:
            conn = _get_conn()
            try:
                cur = conn.cursor()
                cur.execute(
                    "SELECT 1 FROM accounts WHERE username = ?",
                    (username,),
                )
                if cur.fetchone():
                    return app_pb2.RegisterUserResponse(
                        message="Username already exists!"
                    )
                cur.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM messages")
                next_id = int(cur.fetchone()[0])
                cur.execute(
                    "INSERT INTO accounts (username, password) VALUES (?, ?)",
                    (username, password),
                )
                cur.execute(
                    "INSERT INTO messages (id, username, message) VALUES (?, ?, ?)",
                    (next_id, username, "Will update soon."),
                )
                conn.commit()
                return app_pb2.RegisterUserResponse(
                    message=f"Account created for user {username}!"
                )
            finally:
                conn.close()

    def LoginUser(self, request, context):
        username = (request.username or "").strip()
        password = request.password or ""
        with DB_LOCK:
            conn = _get_conn()
            try:
                cur = conn.cursor()
                cur.execute(
                    "SELECT username FROM accounts WHERE username = ? AND password = ?",
                    (username, password),
                )
                row = cur.fetchone()
                if not row:
                    return app_pb2.LoginUserResponse(
                        message="Invalid username or password."
                    )
                cur.execute(
                    "SELECT id FROM messages WHERE username = ?",
                    (username,),
                )
                msg_row = cur.fetchone()
                user_id = msg_row[0] if msg_row else 0
            finally:
                conn.close()

        exp = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
            hours=2
        )
        token = jwt.encode(
            {"user_id": username, "exp": exp},
            JWT_SECRET,
            algorithm=JWT_ALGO,
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")
        context.set_trailing_metadata((("token", token),))
        return app_pb2.LoginUserResponse(message=f"Your id is {user_id}.")

    def getInfo(self, request, context):
        metadata = dict(context.invocation_metadata())
        token = metadata.get("token")
        if not token:
            return app_pb2.getInfoResponse(
                message="Authorization Error.Missing 'token' header"
            )
        try:
            jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])
        except Exception:
            return app_pb2.getInfoResponse(
                message="Authorization Error.Invalid token"
            )

        with DB_LOCK:
            conn = _get_conn()
            try:
                cur = conn.cursor()
                query = "SELECT message FROM messages WHERE id = " + request.id
                cur.execute(query)
                row = cur.fetchone()
                return app_pb2.getInfoResponse(message=row[0])
            finally:
                conn.close()


def serve() -> None:
    init_db(DB_PATH)
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    app_pb2_grpc.add_SimpleAppServicer_to_server(SimpleAppServicer(), server)
    service_names = (
        app_pb2.DESCRIPTOR.services_by_name["SimpleApp"].full_name,
        reflection.SERVICE_NAME,
    )
    reflection.enable_server_reflection(service_names, server)
    server.add_insecure_port("[::]:50051")
    server.start()
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)


if __name__ == "__main__":
    serve()
