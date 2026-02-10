import traceback

import dmPython
from sqlalchemy import create_engine, text

from task.logmanage import read_db_config

db_config = read_db_config()
if db_config.get('host'):
    host = db_config.get('host')
else:
    host = db_config.get('ip', "mysql")
port = db_config['port']
username = db_config['username']
password = db_config['password']
analyse_database = db_config.get("database", "analyse")


def sql_execute(sql, data={}, db="analyse"):
    try:
        # 如果指定了模式，先切换模式
        database = analyse_database
        db_type = db_config.get("db_type", "dm")
        if db_type == "dm":
            conn = dmPython.connect(f'{username}/{password}@{host}:{port}')
            with conn.cursor() as connection:

                connection.execute(f'SET SCHEMA "{database}"'.encode())

                # 然后执行您的查询
                sql = sql.replace('`', '"')
                clean_sql = sql.strip().upper()
                fetchone = []
                fetchall = []
                # 判断SQL类型
                if clean_sql.startswith('SELECT') or clean_sql.startswith('SHOW'):
                    if data is None:
                        connection.execute(sql.encode())
                    else:
                        connection.execute(sql.encode(), data)
                    fetchall = connection.fetchall()
                    if fetchall:
                        fetchone = fetchall[0]
                    else:
                        fetchone = []
                    sql_type = 'query'
                    rowcount = connection.rowcount

                elif clean_sql.startswith('INSERT'):
                    if data is None:
                        connection.execute(sql.encode())
                    else:
                        connection.execute(sql.encode(), data)
                    conn.commit()  # 重要：必须提交
                    sql_type = 'insert'
                    rowcount = connection.rowcount

                elif clean_sql.startswith('UPDATE'):
                    if data is None:
                        connection.execute(sql.encode())
                    else:
                        connection.execute(sql.encode(), data)
                    conn.commit()
                    sql_type = 'update'
                    rowcount = connection.rowcount

                elif clean_sql.startswith('DELETE'):
                    if data is None:
                        connection.execute(sql.encode())
                    else:
                        connection.execute(sql.encode(), data)
                    conn.commit()
                    sql_type = 'delete'
                    rowcount = connection.rowcount

                else:
                    connection.execute(sql.encode())
                    conn.commit()
                    sql_type = 'ddl'
                    rowcount = connection.rowcount

            conn.close()
            return {
                'type': sql_type,
                'fetchall': fetchall,
                'fetchone': fetchone,
                'rowcount': rowcount
            }
        else:
            task_url = f"mysql+mysqlconnector:// {username}:{password}@{host}:{port}/{database}?charset=utf8mb4&collation=utf8mb4_unicode_ci"
            conn = create_engine(task_url, pool_recycle=3600, pool_pre_ping=True)

            with conn.connect() as connection:
                clean_sql = sql.strip().upper()
                # 判断SQL类型
                fetchone = []
                fetchall = []
                if clean_sql.startswith('SELECT') or clean_sql.startswith('SHOW'):
                    if data is None:
                        result = connection.execute(text(sql))
                    else:
                        result = connection.execute(text(sql), data)
                    sql_type = 'query'
                    rowcount = result.rowcount
                    fetchall = result.fetchall()
                    fetchone = fetchall[0]
                elif clean_sql.startswith('INSERT'):
                    if data is None:
                        result = connection.execute(text(sql))
                    else:
                        result = connection.execute(text(sql), data)
                    connection.commit()  # 重要：必须提交
                    sql_type = 'insert'
                    rowcount = result.rowcount
                elif clean_sql.startswith('UPDATE'):
                    if data is None:
                        result = connection.execute(text(sql))
                    else:
                        result = connection.execute(text(sql), data)
                    connection.commit()
                    sql_type = 'update'
                    rowcount = result.rowcount
                elif clean_sql.startswith('DELETE'):
                    if data is None:
                        result = connection.execute(text(sql))
                    else:
                        result = connection.execute(text(sql), data)
                    connection.commit()
                    sql_type = 'delete'
                    rowcount = result.rowcount
                else:
                    result = connection.execute(text(sql))
                    connection.commit()
                    sql_type = 'ddl'
                    rowcount = result.rowcount
            return {
                'type': sql_type,
                'fetchall': fetchall,
                'fetchone': fetchone,
                'rowcount': rowcount
            }
    except Exception as ex:
        traceback.print_exc()
        raise ex
