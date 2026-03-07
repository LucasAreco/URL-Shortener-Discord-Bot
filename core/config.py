import os

class Config:
    def __init__(self):
        self.alphabet_shuffled = os.getenv('ALPHABET_SHUFFLED')
        self.discord_token = os.getenv('DISCORD_TOKEN')

        self.listen_ip = os.getenv("FASTAPI_IP", "0.0.0.0")
        self.base_host = os.getenv("BASE_HOST", "localhost")
        self.redis_host = os.getenv('REDIS_HOST', 'redis')
        self.redis_port = int(os.getenv('REDIS_PORT', 6379))
        self.redirect_host = os.getenv("REDIRECT_HOST", "redirect_server")
        self.redirect_port = int(os.getenv("REDIRECT_PORT", 80))

        self.shorter_host = os.getenv("SHORTER_HOST", "creator_api_service")
        self.shorter_port = int(os.getenv('SHORTER_PORT', 8001))

        self.dynamo_host = os.getenv("DYNAMO_HOST", "dynamodb")
        self.dynamo_port = os.getenv("DYNAMO_PORT", "8000")
        self.dynamo_table_name = os.getenv("DYNAMO_TABLE_NAME", "url_mapping")

        self.aws_region = os.getenv("AWS_REGION", "us-east-1")
        self.aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID", "test")
        self.aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY", "test")

        fast_proto = os.getenv('FASTAPI_PROTOCOL', 'http')
        dyn_proto = os.getenv('DYNAMO_PROTOCOL', 'http')
        short_proto = os.getenv('SHORTER_PROTOCOL', 'http')
        redir_proto = os.getenv('REDIRECT_PROTOCOL', 'http')
        
        self.logger_filename = os.getenv('LOGGER_FILENAME', 'app.log')

        self.base_url = f"{fast_proto}://{self.base_host}/"
        self.dynamo_endpoint = f"{dyn_proto}://{self.dynamo_host}:{self.dynamo_port}"
        self.shortener_endpoint = f"{short_proto}://{self.shorter_host}:{self.shorter_port}/shorten"
        self.redirect_endpoint = f"{redir_proto}://{self.redirect_host}:{self.redirect_port}/stats/"

settings = Config()