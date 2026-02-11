"""
Lambda function to store compass data in database or S3.
"""
import json
from datetime import datetime
from typing import Dict, Any, Optional
import logging
import os
import hashlib

# Setup logging
logger = logging.getLogger()
logger.setLevel(os.environ.get('LOG_LEVEL', 'INFO'))

# Lazy-loaded AWS clients
_s3_client: Optional[Any] = None

def get_s3_client():
    """Lazy load S3 client only when needed."""
    global _s3_client
    if _s3_client is None:
        try:
            import boto3
            _s3_client = boto3.client('s3')
        except Exception as e:
            logger.warning(f"AWS S3 not available: {e}")
            return None
    return _s3_client

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Store compass data for future retrieval.
    
    Event structure:
    {
        "compass_data": {...}
    }
    """
    logger.info("Starting data storage")
    
    try:
        compass_data = event.get('compass_data', {})
        meeting_id = compass_data.get('meeting_id', 'unknown')
        
        # Generate unique storage key
        timestamp = datetime.utcnow()
        date_str = timestamp.strftime('%Y/%m/%d')
        time_str = timestamp.strftime('%H%M%S')
        
        # Create a hash for deduplication
        data_hash = hashlib.md5(
            json.dumps(compass_data, sort_keys=True).encode()
        ).hexdigest()[:8]
        
        # For now, just log and return success
        # In production, this would store to S3 or database
        storage_location = f"compass-data/{date_str}/{meeting_id}_{time_str}_{data_hash}.json"
        
        logger.info(f"Would store data to: {storage_location}")
        logger.info(f"Data size: {len(json.dumps(compass_data))} bytes")
        
        # If S3 bucket is configured, store there
        bucket_name = os.environ.get('COMPASS_BUCKET')
        if bucket_name:
            s3_client = get_s3_client()
            if not s3_client:
                logger.warning("S3 client not available, skipping S3 storage")
            else:
                try:
                    s3_client.put_object(
                        Bucket=bucket_name,
                        Key=storage_location,
                        Body=json.dumps(compass_data, indent=2),
                        ContentType='application/json',
                        Metadata={
                            'meeting_id': meeting_id,
                            'extraction_timestamp': timestamp.isoformat(),
                            'data_hash': data_hash
                        }
                    )
                    logger.info(f"Successfully stored to S3: s3://{bucket_name}/{storage_location}")

                    return {
                        "statusCode": 200,
                        "storage_location": f"s3://{bucket_name}/{storage_location}",
                        "storage_timestamp": timestamp.isoformat(),
                        "data_hash": data_hash,
                        "request_id": context.aws_request_id if context else "local-test"
                    }
                except Exception as s3_error:
                    logger.warning(f"S3 storage failed: {s3_error}, returning mock success")
        
        # Return mock success if no bucket configured
        return {
            "statusCode": 200,
            "storage_location": storage_location,
            "storage_timestamp": timestamp.isoformat(),
            "data_hash": data_hash,
            "mock_storage": True,
            "request_id": context.aws_request_id if context else "local-test"
        }
        
    except Exception as e:
        logger.error(f"Storage failed: {str(e)}")
        return {
            "statusCode": 500,
            "error": str(e),
            "error_type": type(e).__name__,
            "request_id": context.aws_request_id if context else "local-test"
        }