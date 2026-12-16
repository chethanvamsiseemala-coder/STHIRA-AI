BEGIN;

CREATE OR REPLACE FUNCTION public.create_investigation(
    p_property_id UUID,
    p_investigation_type TEXT
)
RETURNS JSONB

LANGUAGE plpgsql

SECURITY DEFINER

SET search_path = ''

AS $$
DECLARE

    v_user_id UUID;
    v_investigation_id UUID;
    v_agents TEXT[];
    v_agent TEXT;
    v_property JSONB;

BEGIN

    v_user_id := auth.uid();

    IF v_user_id IS NULL THEN
        RAISE EXCEPTION 'Authentication required'
        USING ERRCODE = '42501';
    END IF;

    SELECT to_jsonb(p)
    INTO v_property
    FROM public.properties p
    WHERE p.id = p_property_id
    AND p.user_id = v_user_id;

    IF v_property IS NULL THEN
        RAISE EXCEPTION 'Property not found'
        USING ERRCODE = 'P0002';
    END IF;

    CASE p_investigation_type

        WHEN 'full_investigation' THEN

            v_agents := ARRAY[
                'master_agent',
                'document_agent',
                'land_agent',
                'legal_agent',
                'financial_agent',
                'approval_agent',
                'valuation_agent',
                'verification_engine'
            ];

        WHEN 'land_credibility' THEN

            v_agents := ARRAY[
                'land_agent',
                'document_agent',
                'verification_engine'
            ];

        WHEN 'land_rate' THEN

            v_agents := ARRAY[
                'valuation_agent'
            ];

        WHEN 'legal_status' THEN

            v_agents := ARRAY[
                'legal_agent',
                'document_agent'
            ];

        WHEN 'deed_verification' THEN

            v_agents := ARRAY[
                'document_agent',
                'verification_engine'
            ];

        WHEN 'approvals' THEN

            v_agents := ARRAY[
                'approval_agent',
                'document_agent'
            ];

        WHEN 'tax' THEN

            v_agents := ARRAY[
                'financial_agent',
                'document_agent'
            ];

        WHEN 'mortgage' THEN

            v_agents := ARRAY[
                'financial_agent',
                'document_agent',
                'verification_engine'
            ];

        ELSE

            RAISE EXCEPTION
                'Invalid investigation type'
                USING ERRCODE = '22023';

    END CASE;

    INSERT INTO public.investigations (
        user_id,
        property_id,
        investigation_type,
        status,
        progress,
        submitted_inputs
    )
    VALUES (
        v_user_id,
        p_property_id,
        p_investigation_type,
        'pending',
        0,
        jsonb_build_object(
            'property_snapshot',
            v_property
        )
    )
    RETURNING id INTO v_investigation_id;

    FOREACH v_agent IN ARRAY v_agents

    LOOP

        INSERT INTO public.agent_tasks (
            user_id,
            investigation_id,
            agent_name,
            status,
            progress
        )
        VALUES (
            v_user_id,
            v_investigation_id,
            v_agent,
            'pending',
            0
        );

    END LOOP;

    RETURN jsonb_build_object(
        'investigation_id', v_investigation_id,
        'property_id', p_property_id,
        'investigation_type', p_investigation_type,
        'status', 'pending',
        'progress', 0,
        'agents', to_jsonb(v_agents)
    );

END;
$$;

REVOKE ALL ON FUNCTION
public.create_investigation(UUID, TEXT)
FROM PUBLIC, anon;

GRANT EXECUTE ON FUNCTION
public.create_investigation(UUID, TEXT)
TO authenticated;

COMMIT;