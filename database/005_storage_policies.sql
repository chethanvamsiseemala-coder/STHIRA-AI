BEGIN;

-- ==========================================
-- STHIRA AI
-- ROUND 2D.5 - STORAGE ACCESS CONTROLS
-- ==========================================

-- Restrict direct client access to our
-- three private storage buckets.

CREATE POLICY "sthira_backend_only_storage"
ON storage.objects
AS RESTRICTIVE
FOR ALL
TO anon, authenticated

USING (
    bucket_id NOT IN (
        'property-documents',
        'investigation-reports',
        'legal-knowledge'
    )
)

WITH CHECK (
    bucket_id NOT IN (
        'property-documents',
        'investigation-reports',
        'legal-knowledge'
    )
);

COMMIT;