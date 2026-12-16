BEGIN;

-- ==========================================
-- STHIRA AI
-- ROUND 2B.3 - RAG VECTOR DATABASE
-- Embedding dimensions: 768
-- ==========================================

-- Confirm pgvector is available in extensions.

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_extension e
        JOIN pg_namespace n
            ON n.oid = e.extnamespace
        WHERE e.extname = 'vector'
        AND n.nspname = 'extensions'
    ) THEN
        RAISE EXCEPTION
        'pgvector must be installed in extensions schema';
    END IF;
END;
$$;


-- ==========================================
-- 1. PRIVATE PROPERTY DOCUMENT CHUNKS
-- ==========================================

CREATE TABLE public.document_chunks (
    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id)
        ON DELETE CASCADE,

    investigation_id UUID NOT NULL,

    document_id UUID NOT NULL,

    chunk_index INTEGER NOT NULL
        CHECK (chunk_index >= 0),

    page_number INTEGER NOT NULL
        CHECK (page_number > 0),

    content TEXT NOT NULL
        CHECK (length(trim(content)) > 0),

    embedding extensions.vector(768)
        NOT NULL,

    embedding_model TEXT NOT NULL
        DEFAULT 'gemini-embedding-001'
        CHECK (embedding_model = 'gemini-embedding-001'),

    metadata JSONB NOT NULL
        DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW(),

    UNIQUE (document_id, chunk_index),

    FOREIGN KEY (
        document_id,
        investigation_id,
        user_id
    )
    REFERENCES public.documents (
        id,
        investigation_id,
        user_id
    )
    ON DELETE CASCADE
);


-- ==========================================
-- 2. SHARED LEGAL KNOWLEDGE BASE
-- ==========================================

CREATE TABLE public.knowledge_chunks (
    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    source_name TEXT NOT NULL,

    source_url TEXT NOT NULL,

    source_version TEXT NOT NULL
        DEFAULT '1',

    document_title TEXT NOT NULL,

    category TEXT NOT NULL,

    jurisdiction TEXT NOT NULL
        DEFAULT 'Andhra Pradesh',

    chunk_index INTEGER NOT NULL
        CHECK (chunk_index >= 0),

    page_number INTEGER
        CHECK (page_number > 0),

    section_reference TEXT,

    content TEXT NOT NULL
        CHECK (length(trim(content)) > 0),

    embedding extensions.vector(768)
        NOT NULL,

    embedding_model TEXT NOT NULL
        DEFAULT 'gemini-embedding-001'
        CHECK (embedding_model = 'gemini-embedding-001'),

    effective_date DATE,

    verified_at TIMESTAMPTZ,

    is_active BOOLEAN NOT NULL DEFAULT FALSE,

    metadata JSONB NOT NULL
        DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT NOW(),

    UNIQUE (
        source_url,
        source_version,
        chunk_index
    ),

    CHECK (
        NOT is_active OR verified_at IS NOT NULL
    )
);


-- ==========================================
-- 3. DATABASE INDEXES
-- ==========================================

CREATE INDEX idx_document_chunks_user
ON public.document_chunks(user_id);

CREATE INDEX idx_document_chunks_investigation
ON public.document_chunks(
    user_id,
    investigation_id
);

CREATE INDEX idx_document_chunks_document
ON public.document_chunks(document_id);

CREATE INDEX idx_knowledge_chunks_category
ON public.knowledge_chunks(category);

CREATE INDEX idx_knowledge_chunks_jurisdiction
ON public.knowledge_chunks(jurisdiction);

CREATE INDEX idx_knowledge_chunks_active
ON public.knowledge_chunks(is_active);


-- ==========================================
-- 4. FULL-TEXT SEARCH INDEXES
-- ==========================================

CREATE INDEX idx_document_chunks_text
ON public.document_chunks
USING GIN (
    to_tsvector('simple', content)
);

CREATE INDEX idx_knowledge_chunks_text
ON public.knowledge_chunks
USING GIN (
    to_tsvector('simple', content)
);


-- ==========================================
-- 5. ROW LEVEL SECURITY
-- ==========================================

ALTER TABLE public.document_chunks
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.knowledge_chunks
ENABLE ROW LEVEL SECURITY;


-- ==========================================
-- 6. ACCESS PERMISSIONS
-- ==========================================

REVOKE ALL ON TABLE public.document_chunks
FROM PUBLIC, anon, authenticated;

REVOKE ALL ON TABLE public.knowledge_chunks
FROM PUBLIC, anon, authenticated;

GRANT SELECT ON public.document_chunks
TO authenticated;

GRANT SELECT ON public.knowledge_chunks
TO authenticated;

GRANT USAGE ON SCHEMA extensions
TO authenticated;


-- ==========================================
-- 7. PRIVATE DOCUMENT ACCESS POLICY
-- ==========================================

CREATE POLICY "document_chunks_select_own"
ON public.document_chunks
FOR SELECT
TO authenticated
USING (
    (SELECT auth.uid()) = user_id
);


-- ==========================================
-- 8. SHARED KNOWLEDGE ACCESS POLICY
-- ==========================================

CREATE POLICY "knowledge_chunks_select_active"
ON public.knowledge_chunks
FOR SELECT
TO authenticated
USING (
    is_active = TRUE
    AND verified_at IS NOT NULL
    AND (
        effective_date IS NULL
        OR effective_date <= CURRENT_DATE
    )
);


-- ==========================================
-- 9. PRIVATE DOCUMENT SEMANTIC SEARCH
-- ==========================================

CREATE OR REPLACE FUNCTION public.match_document_chunks(
    query_embedding extensions.vector(768),
    filter_investigation_id UUID,
    match_count INTEGER DEFAULT 5
)

RETURNS TABLE (
    chunk_id UUID,
    document_id UUID,
    investigation_id UUID,
    page_number INTEGER,
    chunk_index INTEGER,
    content TEXT,
    similarity DOUBLE PRECISION,
    metadata JSONB
)

LANGUAGE SQL
STABLE
SECURITY INVOKER
SET search_path = ''

AS $$
    SELECT
        dc.id AS chunk_id,
        dc.document_id,
        dc.investigation_id,
        dc.page_number,
        dc.chunk_index,
        dc.content,

        1 - (
            dc.embedding
            OPERATOR(extensions.<=>)
            query_embedding
        ) AS similarity,

        dc.metadata

    FROM public.document_chunks AS dc

    WHERE dc.user_id = (SELECT auth.uid())

    AND dc.investigation_id =
        filter_investigation_id

    AND query_embedding IS NOT NULL

    ORDER BY
        dc.embedding
        OPERATOR(extensions.<=>)
        query_embedding,
        dc.id

    LIMIT LEAST(
        GREATEST(COALESCE(match_count, 5), 1),
        20
    );
$$;


-- ==========================================
-- 10. LEGAL KNOWLEDGE SEMANTIC SEARCH
-- ==========================================

CREATE OR REPLACE FUNCTION public.match_knowledge_chunks(
    query_embedding extensions.vector(768),
    match_count INTEGER DEFAULT 5,
    filter_jurisdiction TEXT DEFAULT 'Andhra Pradesh',
    filter_category TEXT DEFAULT NULL
)

RETURNS TABLE (
    chunk_id UUID,
    source_name TEXT,
    source_url TEXT,
    document_title TEXT,
    category TEXT,
    jurisdiction TEXT,
    page_number INTEGER,
    section_reference TEXT,
    content TEXT,
    similarity DOUBLE PRECISION,
    metadata JSONB
)

LANGUAGE SQL
STABLE
SECURITY INVOKER
SET search_path = ''

AS $$
    SELECT
        kc.id AS chunk_id,
        kc.source_name,
        kc.source_url,
        kc.document_title,
        kc.category,
        kc.jurisdiction,
        kc.page_number,
        kc.section_reference,
        kc.content,

        1 - (
            kc.embedding
            OPERATOR(extensions.<=>)
            query_embedding
        ) AS similarity,

        kc.metadata

    FROM public.knowledge_chunks AS kc

    WHERE kc.is_active = TRUE

    AND kc.verified_at IS NOT NULL

    AND (
        kc.effective_date IS NULL
        OR kc.effective_date <= CURRENT_DATE
    )

    AND kc.jurisdiction IN (
        filter_jurisdiction,
        'India'
    )

    AND (
        filter_category IS NULL
        OR kc.category = filter_category
    )

    AND query_embedding IS NOT NULL

    ORDER BY
        kc.embedding
        OPERATOR(extensions.<=>)
        query_embedding,
        kc.id

    LIMIT LEAST(
        GREATEST(COALESCE(match_count, 5), 1),
        20
    );
$$;


-- ==========================================
-- 11. RESTRICT FUNCTION EXECUTION
-- ==========================================

REVOKE ALL ON FUNCTION
public.match_document_chunks(
    extensions.vector,
    UUID,
    INTEGER
)
FROM PUBLIC, anon;

GRANT EXECUTE ON FUNCTION
public.match_document_chunks(
    extensions.vector,
    UUID,
    INTEGER
)
TO authenticated;


REVOKE ALL ON FUNCTION
public.match_knowledge_chunks(
    extensions.vector,
    INTEGER,
    TEXT,
    TEXT
)
FROM PUBLIC, anon;

GRANT EXECUTE ON FUNCTION
public.match_knowledge_chunks(
    extensions.vector,
    INTEGER,
    TEXT,
    TEXT
)
TO authenticated;


COMMIT;