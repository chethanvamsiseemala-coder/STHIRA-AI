-- Apply after 003 and 004. No schema changes to existing tables.
begin;
create or replace function public.sthira_document_job(
 p_owner uuid, p_document uuid, p_run uuid, p_action text, p_data jsonb default '{}'::jsonb
) returns jsonb language plpgsql security invoker set search_path = '' as $$
declare
 d public.documents%rowtype;
 info jsonb;
 n integer;
begin
 if p_run is null then raise exception 'Missing run'; end if;
 select * into d from public.documents
 where id=p_document and user_id=p_owner for update;
 if not found then return jsonb_build_object('state','missing'); end if;
 info := coalesce(d.metadata->'processing','{}'::jsonb);
 if p_action='claim' then
   if d.processing_status='completed' then return jsonb_build_object('state','completed'); end if;
   if d.processing_status='processing' and d.updated_at > now()-interval '15 minutes' then
     return jsonb_build_object('state','processing');
   end if;
   if not exists(select 1 from public.investigations i where i.id=d.investigation_id
        and i.user_id=p_owner and i.status in ('pending','processing','awaiting_user','queued')) then
      return jsonb_build_object('state','closed');
   end if;
   update public.documents set processing_status='processing', updated_at=now(),
    metadata=coalesce(metadata,'{}'::jsonb) || jsonb_build_object('processing',jsonb_build_object('run',p_run,'stage','reading'))
    where id=d.id;
   return jsonb_build_object('state','claimed');
 end if;
 if d.processing_status <> 'processing' or (info->>'run') is distinct from p_run::text then
    return jsonb_build_object('state','stale');
 end if;
 if p_action='finish' then
    n := jsonb_array_length(p_data->'chunks');
    if n is null or n < 1 or jsonb_typeof(p_data->'facts') is distinct from 'array'
      then raise exception 'Invalid payload'; end if;
    -- Replace only this document's derived rows, in one transaction.
    delete from public.document_chunks where document_id=d.id and user_id=p_owner;
    delete from public.extracted_facts where document_id=d.id and user_id=p_owner;
    insert into public.extracted_facts
      (user_id,investigation_id,document_id,field_name,raw_value,page_number,supporting_quote,extraction_method)
    select p_owner,d.investigation_id,d.id,f->>'field',f->'value',
           (f->>'page')::integer,f->>'quote','gemini'
    from jsonb_array_elements(p_data->'facts') f;
    insert into public.document_chunks
      (user_id,investigation_id,document_id,chunk_index,page_number,content,embedding,embedding_model,metadata)
    select p_owner,d.investigation_id,d.id,(c->>'chunk_index')::int,(c->>'page_number')::int,
      c->>'content',(c->>'embedding')::extensions.vector(768),'gemini-embedding-001',
      jsonb_build_object('ocr_used',p_data->'ocr_used')
    from jsonb_array_elements(p_data->'chunks') c;
    info := jsonb_build_object('stage','completed','chunks',n,'facts',jsonb_array_length(p_data->'facts'),
      'warnings',p_data->'warnings','ocr_used',p_data->'ocr_used');
    update public.documents set processing_status='completed',updated_at=now(),
      document_type=coalesce(p_data->>'document_type',document_type),
      metadata=coalesce(metadata,'{}'::jsonb) || jsonb_build_object('processing',info) where id=d.id;
 elsif p_action='fail' then
    update public.documents set processing_status='failed',updated_at=now(),
      metadata=coalesce(metadata,'{}'::jsonb) || jsonb_build_object('processing',jsonb_build_object(
       'stage','failed','reason',p_data->>'reason')) where id=d.id;
 elsif p_action='progress' then
    update public.documents set updated_at=now(),
      metadata=coalesce(metadata,'{}'::jsonb) || jsonb_build_object('processing',info || jsonb_build_object('stage',p_data->>'stage'))
      where id=d.id;
 else raise exception 'Unknown operation';
 end if;
 return jsonb_build_object('state','ok');
end;
$$;
revoke all on function public.sthira_document_job(uuid,uuid,uuid,text,jsonb) from public,anon,authenticated;
grant execute on function public.sthira_document_job(uuid,uuid,uuid,text,jsonb) to service_role;
notify pgrst, 'reload schema';
commit;
