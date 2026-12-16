import asyncio
import sys

import httpx

from app.core.config import settings


async def check_storage():

    print("=" * 50)
    print("STHIRA AI - STORAGE CONNECTION TEST")
    print("=" * 50)

    if not settings.SUPABASE_URL:
        print("FAIL: SUPABASE_URL is missing")
        return False

    if not settings.SUPABASE_SECRET_KEY:
        print("FAIL: SUPABASE_SECRET_KEY is missing")
        return False

    if not settings.SUPABASE_URL.startswith("https://"):
        print("FAIL: Invalid Supabase URL")
        return False

    print("PASS: Environment variables loaded")

    headers = {
        "apikey": settings.SUPABASE_SECRET_KEY,
    }

    expected_buckets = {
        settings.DOCUMENTS_BUCKET,
        settings.REPORTS_BUCKET,
        settings.KNOWLEDGE_BUCKET,
    }

    try:

        async with httpx.AsyncClient(
            timeout=20.0
        ) as client:

            response = await client.get(
                f"{settings.SUPABASE_URL}/storage/v1/bucket",
                headers=headers,
            )

        if response.status_code != 200:

            print(
                "FAIL: Storage request returned HTTP",
                response.status_code,
            )

            return False

        buckets = response.json()

        if not isinstance(buckets, list):
            print("FAIL: Unexpected storage response")
            return False

        print("PASS: Connected to Supabase Storage")
        print()

        found_buckets = set()

        all_private = True

        for bucket in buckets:

            bucket_id = bucket.get("id")

            if bucket_id not in expected_buckets:
                continue

            found_buckets.add(bucket_id)

            is_public = bucket.get("public")

            if is_public is not False:

                all_private = False

                print(
                    f"FAIL: {bucket_id} is not confirmed private"
                )

            else:

                print(
                    f"PASS: {bucket_id} is private"
                )

        missing = expected_buckets - found_buckets

        if missing:

            print(
                "FAIL: Missing buckets:",
                ", ".join(sorted(missing)),
            )

            return False

        if not all_private:
            return False

        print()
        print("=" * 50)
        print("ALL STORAGE CONNECTION CHECKS PASSED")
        print("=" * 50)

        return True

    except httpx.RequestError:

        print("FAIL: Cannot connect to Supabase")
        return False

    except ValueError:

        print("FAIL: Invalid storage response")
        return False


if __name__ == "__main__":

    success = asyncio.run(check_storage())

    sys.exit(0 if success else 1)