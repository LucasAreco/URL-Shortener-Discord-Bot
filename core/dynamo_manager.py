
import boto3
from core.config import Config

class DynamoManager:
    def __init__(self, config: Config):
        table_name = config.dynamo_table_name
        try:
            self.resource = boto3.resource(
                "dynamodb",
                endpoint_url=config.dynamo_endpoint,
                region_name=config.aws_region,
                aws_access_key_id=config.aws_access_key_id,
                aws_secret_access_key=config.aws_secret_key,
            )
            self.table = self.resource.Table(table_name)
        except:
            return None


    def save_url(self, data: dict):
        return self.table.put_item(
            Item={'short_id': data['short_id'], 
                'long_url': data['long_url'], 
                'clicks': data['clicks'], 
                'created_at': data['created_at'], 
                'expires_at': data['expires_at']
            }
        )

    def update_clicks(self, short_id: str, amount: int):
        self.table.update_item(
            Key={'short_id': short_id},
            UpdateExpression="ADD clicks :val",
            ExpressionAttributeValues={':val': amount}
    )

    def get_url(self, short_id: str) -> str:
        response = self.table.get_item(Key={'short_id': short_id})
        item = response.get('Item')
        if item:
            return item["long_url"]
        return None
    
    def get_stats(self, short_id) -> dict:
        response = self.table.get_item(Key={'short_id': short_id})
        item = response.get('Item')
        if item:
            return {"long_url": str(item["long_url"]), "clicks": int(item["clicks"]), "expire_at": float(item["expires_at"])}
        return None
    




