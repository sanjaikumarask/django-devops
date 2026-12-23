"""Bounded dependency readiness checks for container startup."""

import argparse
import os
import socket
import time
import urllib.request

import psycopg2
import redis


def log(message):
    print(f"[readiness] {message}", flush=True)


def check_postgres():
    connection = psycopg2.connect(
        host=os.environ["POSTGRES_HOST"],
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=3,
        options="-c statement_timeout=3000",
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")

            if cursor.fetchone() != (1,):
                raise RuntimeError("Unexpected database response")
    finally:
        connection.close()


def check_redis():
    client = redis.Redis(
        host=os.getenv("REDIS_HOST", "redis"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        password=os.getenv("REDIS_PASSWORD") or None,
        socket_connect_timeout=3,
        socket_timeout=3,
    )

    try:
        if client.ping() is not True:
            raise RuntimeError("Redis PING failed")
    finally:
        client.close()


def check_kafka():
    host = os.getenv("KAFKA_HOST", "redpanda")
    port = int(os.getenv("KAFKA_PORT", "9092"))

    with socket.create_connection(
        (host, port),
        timeout=3,
    ):
        pass


def wait_for(name, check, timeout, interval):
    deadline = time.monotonic() + timeout
    attempt = 0

    while True:
        attempt += 1

        try:
            check()
            log(f"{name}: READY after {attempt} attempt(s)")
            return

        except Exception as exc:
            remaining = deadline - time.monotonic()

            if remaining <= 0:
                raise RuntimeError(
                    f"{name}: readiness timeout after "
                    f"{timeout}s ({type(exc).__name__})"
                ) from None

            log(
                f"{name}: not ready "
                f"({type(exc).__name__}); retrying"
            )

            time.sleep(min(interval, remaining))


def check_http(url):
    with urllib.request.urlopen(url, timeout=3) as response:
        if response.status != 200:
            raise RuntimeError(
                f"Unexpected HTTP status: {response.status}"
            )

    log("HTTP health check: PASS")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        default="web",
    )

    parser.add_argument(
        "--http",
        metavar="URL",
    )

    args = parser.parse_args()

    try:
        if args.http:
            check_http(args.http)
            return 0

        timeout = int(
            os.getenv("READINESS_TIMEOUT_SECONDS", "90")
        )

        interval = float(
            os.getenv("READINESS_RETRY_SECONDS", "2")
        )

        if timeout <= 0 or interval <= 0:
            raise ValueError(
                "Readiness timeout and interval must be positive"
            )

        wait_for(
            "PostgreSQL",
            check_postgres,
            timeout,
            interval,
        )

        wait_for(
            "Redis",
            check_redis,
            timeout,
            interval,
        )

        if args.mode not in ("web", "test"):
            wait_for(
                "Kafka TCP",
                check_kafka,
                timeout,
                interval,
            )

        log("All required dependencies are ready")
        return 0

    except Exception as exc:
        log(f"FAILED: {type(exc).__name__}")

        if isinstance(exc, RuntimeError):
            log(str(exc))

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
