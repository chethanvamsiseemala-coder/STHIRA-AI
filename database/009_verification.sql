BEGIN;
-- Replace only this engine's findings. Abort the entire write on any invalid row.
CREATE OR REPLACE FUNCTION public.sthira_save_review(
 p_owner uuid, p_case uuid, p_rows jsonb
) RETURNS integer LANGUAGE plpgsql SECURITY INVOKER SET search_path='' AS $$
DECLARE n integer;
BEGIN
 PERFORM pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(p_case::text, 33));
 PERFORM 1 FROM public.investigations WHERE id=p_case AND user_id=p_owner;
 IF NOT FOUND OR jsonb_typeof(p_rows) IS DISTINCT FROM 'array'
    OR jsonb_array_length(p_rows) NOT BETWEEN 1 AND 900 THEN
    RAISE EXCEPTION 'Invalid review';
 END IF;
 DELETE FROM public.findings WHERE user_id=p_owner AND investigation_id=p_case
   AND agent_name='document_review_33';
 INSERT INTO public.findings (user_id,investigation_id,agent_name,category,field,title,
   status,severity,explanation,recommended_action,details)
 SELECT p_owner,p_case,'document_review_33',r->>'category',r->>'field',r->>'title',
   r->>'status',r->>'severity',r->>'explanation',r->>'recommended_action',r->'details'
 FROM jsonb_array_elements(p_rows) AS a(r);
 GET DIAGNOSTICS n = ROW_COUNT;
 RETURN n;
END;
$$;
REVOKE ALL ON FUNCTION public.sthira_save_review(uuid,uuid,jsonb) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.sthira_save_review(uuid,uuid,jsonb) TO service_role;
GRANT SELECT,INSERT,DELETE ON public.findings TO service_role;
GRANT SELECT ON public.investigations TO service_role;
NOTIFY pgrst,'reload schema';
COMMIT;
