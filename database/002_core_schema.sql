BEGIN;

-- ==========================================
-- STHIRA AI
-- ROUND 2B.1 - CORE DATABASE SCHEMA
-- ==========================================

-- 1. USER PROFILES

CREATE TABLE public.profiles (
    id UUID PRIMARY KEY
        REFERENCES auth.users(id)
        ON DELETE CASCADE,

    full_name TEXT,

    phone TEXT,

    preferred_language TEXT
        NOT NULL DEFAULT 'English',

    created_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW()
);


-- 2. PROPERTIES

CREATE TABLE public.properties (
    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id)
        ON DELETE CASCADE,

    property_name TEXT,

    property_type TEXT NOT NULL
        CHECK (
            property_type IN (
                'agricultural_land',
                'open_plot',
                'apartment',
                'independent_house',
                'commercial'
            )
        ),

    state TEXT NOT NULL
        DEFAULT 'Andhra Pradesh',

    district TEXT,

    mandal TEXT,

    village TEXT,

    locality TEXT,

    survey_number TEXT,

    subdivision TEXT,

    lpm_number TEXT,

    registration_number TEXT,

    registration_year INTEGER,

    sro_name TEXT,

    extent NUMERIC(18,6)
        CHECK (extent > 0),

    extent_unit TEXT,

    seller_name TEXT,

    asking_price NUMERIC(18,2)
        CHECK (asking_price >= 0),

    additional_details JSONB
        NOT NULL DEFAULT '{}'::jsonb,

    created_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW(),

    UNIQUE (id, user_id)
);


-- 3. INVESTIGATIONS

CREATE TABLE public.investigations (
    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id)
        ON DELETE CASCADE,

    property_id UUID,

    investigation_type TEXT NOT NULL
        CHECK (
            investigation_type IN (
                'full_investigation',
                'land_credibility',
                'land_rate',
                'legal_status',
                'deed_verification',
                'approvals',
                'tax',
                'mortgage'
            )
        ),

    status TEXT NOT NULL
        DEFAULT 'pending'
        CHECK (
            status IN (
                'pending',
                'queued',
                'processing',
                'awaiting_user',
                'completed',
                'partial',
                'failed',
                'cancelled'
            )
        ),

    progress INTEGER NOT NULL
        DEFAULT 0
        CHECK (progress BETWEEN 0 AND 100),

    submitted_inputs JSONB
        NOT NULL DEFAULT '{}'::jsonb,

    summary TEXT,

    risk_level TEXT
        CHECK (
            risk_level IN (
                'low',
                'moderate',
                'high',
                'critical',
                'unknown'
            )
        ),

    created_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW(),

    completed_at TIMESTAMPTZ,

    UNIQUE (id, user_id),

    CONSTRAINT investigation_property_owner_fk
        FOREIGN KEY (property_id, user_id)
        REFERENCES public.properties(id, user_id)
);


-- 4. AGENT TASKS

CREATE TABLE public.agent_tasks (
    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES auth.users(id)
        ON DELETE CASCADE,

    investigation_id UUID NOT NULL,

    agent_name TEXT NOT NULL
        CHECK (
            agent_name IN (
                'master_agent',
                'land_agent',
                'document_agent',
                'legal_agent',
                'financial_agent',
                'approval_agent',
                'valuation_agent',
                'verification_engine'
            )
        ),

    status TEXT NOT NULL
        DEFAULT 'pending'
        CHECK (
            status IN (
                'pending',
                'queued',
                'processing',
                'completed',
                'failed',
                'awaiting_user',
                'inaccessible',
                'skipped',
                'cancelled'
            )
        ),

    progress INTEGER NOT NULL
        DEFAULT 0
        CHECK (progress BETWEEN 0 AND 100),

    attempts INTEGER NOT NULL
        DEFAULT 0
        CHECK (attempts >= 0),

    input_data JSONB
        NOT NULL DEFAULT '{}'::jsonb,

    result_data JSONB
        NOT NULL DEFAULT '{}'::jsonb,

    error_message TEXT,

    started_at TIMESTAMPTZ,

    completed_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ
        NOT NULL DEFAULT NOW(),

    CONSTRAINT agent_investigation_owner_fk
        FOREIGN KEY (investigation_id, user_id)
        REFERENCES public.investigations(id, user_id)
        ON DELETE CASCADE,

    UNIQUE (investigation_id, agent_name)
);


-- ==========================================
-- AUTOMATIC TIMESTAMP UPDATES
-- ==========================================

CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
SET search_path = ''
AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

CREATE TRIGGER profiles_updated_at
BEFORE UPDATE ON public.profiles
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER properties_updated_at
BEFORE UPDATE ON public.properties
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER investigations_updated_at
BEFORE UPDATE ON public.investigations
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

CREATE TRIGGER agent_tasks_updated_at
BEFORE UPDATE ON public.agent_tasks
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();


-- ==========================================
-- AUTOMATIC USER PROFILE CREATION
-- ==========================================

CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
BEGIN
    INSERT INTO public.profiles (
        id,
        full_name
    )
    VALUES (
        NEW.id,
        NEW.raw_user_meta_data ->> 'full_name'
    )
    ON CONFLICT (id) DO NOTHING;

    RETURN NEW;
END;
$$;

REVOKE ALL ON FUNCTION public.handle_new_user()
FROM PUBLIC, anon, authenticated;

CREATE TRIGGER sthira_auth_user_created
AFTER INSERT ON auth.users
FOR EACH ROW
EXECUTE FUNCTION public.handle_new_user();


-- CREATE PROFILES FOR EXISTING AUTH USERS

INSERT INTO public.profiles (
    id,
    full_name
)
SELECT
    id,
    raw_user_meta_data ->> 'full_name'
FROM auth.users
ON CONFLICT (id) DO NOTHING;


-- ==========================================
-- DATABASE INDEXES
-- ==========================================

CREATE INDEX idx_properties_user
ON public.properties(user_id);

CREATE INDEX idx_properties_identity
ON public.properties(
    user_id,
    state,
    district,
    mandal,
    village,
    survey_number
);

CREATE INDEX idx_investigations_history
ON public.investigations(
    user_id,
    created_at DESC
);

CREATE INDEX idx_investigations_property
ON public.investigations(property_id);

CREATE INDEX idx_investigations_status
ON public.investigations(user_id, status);

CREATE INDEX idx_agent_tasks_status
ON public.agent_tasks(investigation_id, status);

CREATE INDEX idx_agent_tasks_user
ON public.agent_tasks(user_id);


-- ==========================================
-- ROW LEVEL SECURITY
-- ==========================================

ALTER TABLE public.profiles
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.properties
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.investigations
ENABLE ROW LEVEL SECURITY;

ALTER TABLE public.agent_tasks
ENABLE ROW LEVEL SECURITY;


-- ==========================================
-- EXPLICIT DATABASE PERMISSIONS
-- ==========================================

REVOKE ALL ON TABLE
    public.profiles,
    public.properties,
    public.investigations,
    public.agent_tasks
FROM PUBLIC, anon, authenticated;

GRANT SELECT ON public.profiles
TO authenticated;

GRANT UPDATE (
    full_name,
    phone,
    preferred_language
)
ON public.profiles
TO authenticated;

GRANT SELECT, INSERT, UPDATE
ON public.properties
TO authenticated;

GRANT SELECT
ON public.investigations
TO authenticated;

GRANT SELECT
ON public.agent_tasks
TO authenticated;


-- ==========================================
-- PROFILE POLICIES
-- ==========================================

CREATE POLICY "profiles_select_own"
ON public.profiles
FOR SELECT
TO authenticated
USING (
    (SELECT auth.uid()) = id
);

CREATE POLICY "profiles_update_own"
ON public.profiles
FOR UPDATE
TO authenticated
USING (
    (SELECT auth.uid()) = id
)
WITH CHECK (
    (SELECT auth.uid()) = id
);


-- ==========================================
-- PROPERTY POLICIES
-- ==========================================

CREATE POLICY "properties_select_own"
ON public.properties
FOR SELECT
TO authenticated
USING (
    (SELECT auth.uid()) = user_id
);

CREATE POLICY "properties_insert_own"
ON public.properties
FOR INSERT
TO authenticated
WITH CHECK (
    (SELECT auth.uid()) = user_id
);

CREATE POLICY "properties_update_own"
ON public.properties
FOR UPDATE
TO authenticated
USING (
    (SELECT auth.uid()) = user_id
)
WITH CHECK (
    (SELECT auth.uid()) = user_id
);


-- ==========================================
-- INVESTIGATION POLICIES
-- ==========================================

CREATE POLICY "investigations_select_own"
ON public.investigations
FOR SELECT
TO authenticated
USING (
    (SELECT auth.uid()) = user_id
);


-- ==========================================
-- AGENT TASK POLICIES
-- ==========================================

CREATE POLICY "agent_tasks_select_own"
ON public.agent_tasks
FOR SELECT
TO authenticated
USING (
    (SELECT auth.uid()) = user_id
);

COMMIT;