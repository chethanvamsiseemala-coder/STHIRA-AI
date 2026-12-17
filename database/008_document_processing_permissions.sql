-- STHIRA AI
-- Round 3.1.7
-- Backend document processing permissions

BEGIN;

GRANT SELECT, INSERT, UPDATE
ON public.documents
TO service_role;

GRANT SELECT
ON public.investigations
TO service_role;

GRANT SELECT, INSERT, DELETE
ON public.extracted_facts
TO service_role;

GRANT SELECT, INSERT, DELETE
ON public.document_chunks
TO service_role;

GRANT EXECUTE
ON FUNCTION public.sthira_document_job(
    uuid, uuid, uuid, text, jsonb
)
TO service_role;

COMMIT;
