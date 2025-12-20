--
-- PostgreSQL database dump
--

-- Dumped from database version 16.2
-- Dumped by pg_dump version 16.2

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: download; Type: SCHEMA; Schema: -; 
--

CREATE SCHEMA download;

GO;


--
-- Name: download_status; Type: TYPE; Schema: download; 
--

CREATE TYPE download.download_status AS ENUM (
    'PENDING',
    'PROCESSING',
    'READY',
    'EXPIRED'
);


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: download_agreement; Type: TABLE; Schema: download; 
--

CREATE TABLE download.download_agreement (
    id character(36) NOT NULL,
    user_details_id character(36) NOT NULL,
    dataset_id character(36) NOT NULL,
    research_purpose character varying NOT NULL,
    license_accepted boolean NOT NULL,
    attestation_accepted boolean NOT NULL,
    created_at bigint NOT NULL,
    updated_on bigint NOT NULL
);


--
-- Name: download_files; Type: TABLE; Schema: download; 
--

CREATE TABLE download.download_files (
    id bigint NOT NULL,
    download_request_id character(36) NOT NULL,
    created_at timestamp without time zone NOT NULL,
    identifier character(36) NOT NULL,
    seed character(36) NOT NULL,
    salt character(32) NOT NULL,
    input_file_hash character(32) NOT NULL,
    output_file_hash character(32) NOT NULL,
    input_file_path character varying NOT NULL,
    output_file_path character varying NOT NULL
);


--
-- Name: download_files_id_seq; Type: SEQUENCE; Schema: download; 
--

CREATE SEQUENCE download.download_files_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: download_files_id_seq; Type: SEQUENCE OWNED BY; Schema: download; 
--

ALTER SEQUENCE download.download_files_id_seq OWNED BY download.download_files.id;


--
-- Name: download_request; Type: TABLE; Schema: download; 
--

CREATE TABLE download.download_request (
    id character(36) NOT NULL,
    user_details_id character(36) NOT NULL,
    dataset_id character(36) NOT NULL,
    download_agreement_id character(36) NOT NULL,
    folders_selected json NOT NULL,
    status download.download_status DEFAULT 'PENDING'::download.download_status NOT NULL,
    download_uri character varying,
    download_key text,
    secure_hash character(64),
    created_at bigint NOT NULL,
    updated_on bigint NOT NULL,
    instance_id text
);


--
-- Name: download_user_details; Type: TABLE; Schema: download; 
--

CREATE TABLE download.download_user_details (
    id character(36) NOT NULL,
    email character varying NOT NULL,
    given_name character varying,
    family_name character varying,
    affiliation character varying,
    organization character varying,
    phone character varying,
    created_at bigint NOT NULL,
    updated_on bigint NOT NULL
);


--
-- Name: download_files id; Type: DEFAULT; Schema: download; 
--

ALTER TABLE ONLY download.download_files ALTER COLUMN id SET DEFAULT nextval('download.download_files_id_seq'::regclass);


--
-- Name: download_agreement download_agreement_pkey; Type: CONSTRAINT; Schema: download; 
--

ALTER TABLE ONLY download.download_agreement
    ADD CONSTRAINT download_agreement_pkey PRIMARY KEY (id);


--
-- Name: download_files download_files_id; Type: CONSTRAINT; Schema: download; 
--

ALTER TABLE ONLY download.download_files
    ADD CONSTRAINT download_files_id PRIMARY KEY (id);


--
-- Name: download_request download_request_pkey; Type: CONSTRAINT; Schema: download; 
--

ALTER TABLE ONLY download.download_request
    ADD CONSTRAINT download_request_pkey PRIMARY KEY (id);


--
-- Name: download_user_details download_user_details_email_key; Type: CONSTRAINT; Schema: download; 
--

ALTER TABLE ONLY download.download_user_details
    ADD CONSTRAINT download_user_details_email_key UNIQUE (email);


--
-- Name: download_user_details download_user_details_pkey; Type: CONSTRAINT; Schema: download; 
--

ALTER TABLE ONLY download.download_user_details
    ADD CONSTRAINT download_user_details_pkey PRIMARY KEY (id);


--
-- Name: download_agreement download_agreement_dataset_id_fkey; Type: FK CONSTRAINT; Schema: download; 
--

ALTER TABLE ONLY download.download_agreement
    ADD CONSTRAINT download_agreement_dataset_id_fkey FOREIGN KEY (dataset_id) REFERENCES public.published_dataset(id);


--
-- Name: download_agreement download_agreement_user_details_id_fkey; Type: FK CONSTRAINT; Schema: download; 
--

ALTER TABLE ONLY download.download_agreement
    ADD CONSTRAINT download_agreement_user_details_id_fkey FOREIGN KEY (user_details_id) REFERENCES download.download_user_details(id);


--
-- Name: download_files download_files_download_request_id_fkey; Type: FK CONSTRAINT; Schema: download; 
--

ALTER TABLE ONLY download.download_files
    ADD CONSTRAINT download_files_download_request_id_fkey FOREIGN KEY (download_request_id) REFERENCES download.download_request(id);


--
-- Name: download_request download_request_dataset_id_fkey; Type: FK CONSTRAINT; Schema: download; 
--

ALTER TABLE ONLY download.download_request
    ADD CONSTRAINT download_request_dataset_id_fkey FOREIGN KEY (dataset_id) REFERENCES public.published_dataset(id);


--
-- Name: download_request download_request_download_agreement_id_fkey; Type: FK CONSTRAINT; Schema: download; 
--

ALTER TABLE ONLY download.download_request
    ADD CONSTRAINT download_request_download_agreement_id_fkey FOREIGN KEY (download_agreement_id) REFERENCES download.download_agreement(id);


--
-- Name: download_request download_request_user_details_id_fkey; Type: FK CONSTRAINT; Schema: download; 
--

ALTER TABLE ONLY download.download_request
    ADD CONSTRAINT download_request_user_details_id_fkey FOREIGN KEY (user_details_id) REFERENCES download.download_user_details(id);

--
-- PostgreSQL database dump complete
--

