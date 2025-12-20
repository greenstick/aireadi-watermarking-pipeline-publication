import logging

from sys import stdout
from typing import Tuple, Optional, Any

import psycopg2
from psycopg2.extras import execute_values

import util.config as config
from datatypes.exceptions import (
    QueryFailedError,
    DatabaseConnectionError,
    QueryResultError,
)


#####
# Global Set Up
#####
logging.basicConfig(stream=stdout, level=logging.INFO)


#####
# Helper Methods
#####
def _db_conn(conn_string: Optional[str]) -> psycopg2.extensions.connection:
    """Creates a database connection

    Returns:
        conn: database connection object
    """

    conn = psycopg2.connect(conn_string)
    return conn


#####
# Database Interface Methods
#####
def select_query(
    fetch: str,
    query: str,
    args: Optional[Tuple[Any]] = None,
    allow_no_result: bool = False,
    conn_string: Optional[str] = config.DB_CONNECTION_STRING,
):
    """TODO: Docstring"""
    # Establish connection
    try:
        conn = _db_conn(conn_string)
    except BaseException as e:
        logging.error(f"Failed to connect to database {conn_string}")
        raise DatabaseConnectionError(e, conn_string)

    # Perform the query
    cur = conn.cursor()
    try:
        if args is None:
            cur.execute(query)
        else:
            cur.execute(query, args)
    except BaseException as e:
        logging.warning("Query execution failed")
        cur.close()
        conn.close()
        raise QueryFailedError(e, query, args=args)

    # Handle no results
    if cur.rowcount <= 0:
        if allow_no_result:
            return None
        else:
            cur.close()
            conn.close()
            raise QueryResultError("No results for SELECT query")

    # Fetch query results based on fetch argument
    if fetch == "one":
        try:
            result = cur.fetchone()
        except psycopg2.ProgrammingError as e:
            cur.close()
            conn.close()
            logging.warning(f"Error fetching {fetch} data from SELECT query")
            raise QueryResultError(e)
    elif fetch == "all":
        try:
            result = cur.fetchall()
        except psycopg2.ProgrammingError as e:
            cur.close()
            conn.close()
            logging.warning(f"Error fetching {fetch} data from SELECT query")
            raise QueryResultError(e)
    else:
        cur.close()
        conn.close()
        msg = f"Invalid argument to select_query() method: fetch={fetch}"
        raise ValueError(msg)

    # Clean up and return select query result
    cur.close()
    conn.close()
    return result


def insert_query(
    query: str,
    args: Tuple[Any],
    bulk_insert: bool = False,
    conn_string: Optional[str] = config.DB_CONNECTION_STRING,
):
    """Insert into the database. Optional args can be included and perform a bulk insert"""
    # Establish connection
    try:
        conn = _db_conn(conn_string)
    except BaseException as e:
        logging.warning(f"Failed to connect to database {conn_string}")
        raise DatabaseConnectionError(e, conn_string)

    # Perform the query
    cur = conn.cursor()
    try:
        if args is None:
            cur.execute(query)
        else:
            if bulk_insert:
                execute_values(cur=cur, sql=query, argslist=args, page_size=1000)
            else:
                cur.execute(query, args)
    except BaseException as e:
        logging.warning("Query execution failed")
        cur.close()
        conn.close()
        raise QueryFailedError(e, query, args=args)

    # Commit query and clean up
    conn.commit()
    cur.close()
    conn.close()


def update_query(
    query: str,
    args: Tuple[Any],
    conn_string: Optional[str] = config.DB_CONNECTION_STRING,
):
    """TODO: Docstring"""
    # Establish connection
    try:
        conn = _db_conn(conn_string)
    except BaseException as e:
        logging.warning(f"Failed to connect to database {conn_string}")
        raise DatabaseConnectionError(e)

    # Perform the query
    cur = conn.cursor()
    try:
        if args is None:
            cur.execute(query)
        else:
            cur.execute(query, args)
    except BaseException as e:
        logging.warning("Query execution failed")
        cur.close()
        conn.close()
        raise QueryFailedError(e, query, args=args)

    # Commit query and clean up
    conn.commit()
    cur.close()
    conn.close()
