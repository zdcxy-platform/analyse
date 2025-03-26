from task.logmanage import read_db_config

db_config = read_db_config()
ip = db_config['ip']
port = db_config['port']
username = db_config['username']
password = db_config['password']
database = db_config['database']
db_config_pymysql = {'host': ip, 'port': int(port), 'user': username, 'password': password, 'db': database,
                     'charset': 'utf8mb4'}
