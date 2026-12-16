BEGIN;

-- ==========================================
-- STHIRA AI
-- ROUND 2B.2 - DOCUMENTS AND EVIDENCE
-- ==========================================

-- 1. DOCUMENTS

CREATE TABLE public.documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id) ON DELETE CASCADE,

    investigation_id UUID NOT NULL,

    file_name TEXT NOT NULL,

    file_path TEXT NOT NULL UNIQUE,

    file_type TEXT NOT NULL,

    file_size BIGINT CHECK (file_size > 0),

    file_hash TEXT,

    document_type TEXT,

    page_count INTEGER CHECK (page_count > 0),

    processing_status TEXT NOT NULL DEFAULT 'uploaded'
        CHECK (processing_status IN (
            'uploaded',
            'processing',
            'completed',
            'ocr_required',
            'failed'
        )),

    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (id, user_id),

    UNIQUE (id, investigation_id, user_id),

    FOREIGN KEY (investigation_id, user_id)
        REFERENCES public.investigations(id, user_id)
        ON DELETE CASCADE
);


-- 2. EXTRACTED FACTS

CREATE TABLE public.extracted_facts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id) ON DELETE CASCADE,

    document_id UUID NOT NULL,

    investigation_id UUID NOT NULL,

    field_name TEXT NOT NULL,

    raw_value JSONB,

    normalized_value JSONB,

    page_number INTEGER CHECK (page_number > 0),

    supporting_quote TEXT,

    extraction_method TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    FOREIGN KEY (
        document_id,
        investigation_id,
        user_id
    )
    REFERENCES public.documents(
        id,
        investigation_id,
        user_id
    )
    ON DELETE CASCADE
);


-- 3. EVIDENCE

CREATE TABLE public.evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id) ON DELETE CASCADE,

    investigation_id UUID NOT NULL,

    document_id UUID,

    source_name TEXT NOT NULL,

    source_url TEXT,

    source_type TEXT NOT NULL
        CHECK (source_type IN (
            'uploaded_document',
            'government_portal',
            'official_record',
            'legal_document',
            'user_input',
            'other'
        )),

    retrieval_method TEXT,

    page_number INTEGER CHECK (page_number > 0),

    supporting_quote TEXT,

    original_data JSONB NOT NULL DEFAULT '{}'::jsonb,

    retrieved_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (id, investigation_id, user_id),

    FOREIGN KEY (investigation_id, user_id)
        REFERENCES public.investigations(id, user_id)
        ON DELETE CASCADE,

    FOREIGN KEY (
        document_id,
        investigation_id,
        user_id
    )
    REFERENCES public.documents(
        id,
        investigation_id,
        user_id
    )
    ON DELETE CASCADE
);


-- 4. FINDINGS

CREATE TABLE public.findings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id) ON DELETE CASCADE,

    investigation_id UUID NOT NULL,

    agent_name TEXT,

    category TEXT NOT NULL,

    field TEXT,

    title TEXT NOT NULL,

    status TEXT NOT NULL
        CHECK (status IN (
            'verified_match',
            'potential_match',
            'discrepancy',
            'insufficient_evidence',
            'no_match_found',
            'not_searched',
            'inaccessible',
            'pending_approval',
            'outdated'
        )),

    severity TEXT NOT NULL DEFAULT 'unknown'
        CHECK (severity IN (
            'info',
            'low',
            'moderate',
            'high',
            'critical',
            'unknown'
        )),

    explanation TEXT NOT NULL,

    recommended_action TEXT,

    evidence_confidence TEXT
        CHECK (evidence_confidence IN (
            'low',
            'medium',
            'high',
            'unknown'
        )),

    details JSONB NOT NULL DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (id, investigation_id, user_id),

    FOREIGN KEY (investigation_id, user_id)
        REFERENCES public.investigations(id, user_id)
        ON DELETE CASCADE
);


-- 5. FINDING AND EVIDENCE RELATIONSHIPS

CREATE TABLE public.finding_evidence (
    finding_id UUID NOT NULL,

    evidence_id UUID NOT NULL,

    investigation_id UUID NOT NULL,

    user_id UUID NOT NULL
        REFERENCES auth.users(id) ON DELETE CASCADE,

    PRIMARY KEY (finding_id, evidence_id),

    FOREIGN KEY (
        finding_id,
        investigation_id,
        user_id
    )
    REFERENCES public.findings(
        id,
        investigation_id,
        user_id
    )
    ON DELETE CASCADE,

    FOREIGN KEY (
        evidence_id,
        investigation_id,
        user_id
    )
    REFERENCES public.evidence(
        id,
        investigation_id,
        user_id
    )
    ON DELETE CASCADE
);


-- 6. REPORTS

CREATE TABLE public.reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id) ON DELETE CASCADE,

    investigation_id UUID NOT NULL,

    version INTEGER NOT NULL DEFAULT 1
        CHECK (version > 0),

    report_title TEXT NOT NULL,

    report_data JSONB NOT NULL DEFAULT '{}'::jsonb,

    file_path TEXT UNIQUE,

    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN (
            'pending',
            'generating',
            'completed',
            'failed'
        )),

    generated_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (investigation_id, version),

    FOREIGN KEY (investigation_id, user_id)
        REFERENCES public.investigations(id, user_id)
        ON DELETE CASCADE
);


-- 7. CONVERSATIONS

CREATE TABLE public.conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id) ON DELETE CASCADE,

    investigation_id UUID,

    title TEXT NOT NULL DEFAULT 'New Conversation',

    conversation_type TEXT NOT NULL
        DEFAULT 'general'
        CHECK (conversation_type IN (
            'general',
            'investigation'
        )),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (id, user_id),

    CHECK (
        (conversation_type = 'general'
            AND investigation_id IS NULL)
        OR
        (conversation_type = 'investigation'
            AND investigation_id IS NOT NULL)
    ),

    FOREIGN KEY (investigation_id, user_id)
        REFERENCES public.investigations(id, user_id)
        ON DELETE CASCADE
);


-- 8. MESSAGES

CREATE TABLE public.messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id) ON DELETE CASCADE,

    conversation_id UUID NOT NULL,

    role TEXT NOT NULL
        CHECK (role IN (
            'user',
            'assistant'
        )),

    content TEXT NOT NULL,

    source_references JSONB NOT NULL
        DEFAULT '[]'::jsonb,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    FOREIGN KEY (conversation_id, user_id)
        REFERENCES public.conversations(id, user_id)
        ON DELETE CASCADE
);


-- ==========================================
-- TIMESTAMP TRIGGERS
-- ==========================================

CREATE TRIGGER documents_updated_at
BEFORE UPDATE ON public.documents
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER conversations_updated_at
BEFORE UPDATE ON public.conversations
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();


-- ==========================================
-- DATABASE INDEXES
-- ==========================================

CREATE INDEX idx_documents_user
ON public.documents(user_id);

CREATE INDEX idx_documents_investigation
ON public.documents(investigation_id);

CREATE INDEX idx_documents_hash
ON public.documents(user_id, file_hash);

CREATE INDEX idx_facts_document
ON public.extracted_facts(document_id);

CREATE INDEX idx_facts_investigation
ON public.extracted_facts(investigation_id);

CREATE INDEX idx_facts_field
ON public.extracted_facts(investigation_id, field_name);

CREATE INDEX idx_evidence_investigation
ON public.evidence(investigation_id);

CREATE INDEX idx_evidence_document
ON public.evidence(document_id);

CREATE INDEX idx_findings_investigation
ON public.findings(investigation_id);

CREATE INDEX idx_findings_severity
ON public.findings(investigation_id, severity);

CREATE INDEX idx_finding_evidence_evidence
ON public.finding_evidence(evidence_id);

CREATE INDEX idx_reports_user
ON public.reports(user_id, created_at DESC);

CREATE INDEX idx_conversations_user
ON public.conversations(user_id, updated_at DESC);

CREATE INDEX idx_messages_conversation
ON public.messages(conversation_id, created_at);


-- ==========================================
-- ROW LEVEL SECURITY AND ACCESS POLICIES
-- ==========================================

DO $$
DECLARE
    table_name TEXT;
BEGIN

    FOREACH table_name IN ARRAY ARRAY[
        'documents',
        'extracted_facts',
        'evidence',
        'findings',
        'finding_evidence',
        'reports',
        'conversations',
        'messages'
    ]

    LOOP

        EXECUTE format(
            'ALTER TABLE public.%I
             ENABLE ROW LEVEL SECURITY',
            table_name
        );

        EXECUTE format(
            'REVOKE ALL ON TABLE public.%I
             FROM PUBLIC, anon, authenticated',
            table_name
        );

        EXECUTE format(
            'GRANT SELECT ON TABLE public.%I
             TO authenticated',
            table_name
        );

        EXECUTE format(
            'CREATE POLICY %I
             ON public.%I
             FOR SELECT
             TO authenticated
             USING (
                (SELECT auth.uid()) = user_id
             )',
            table_name || '_select_own',
            table_name
        );

    END LOOP;

END;
$$;

COMMIT;