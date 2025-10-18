"""
AWS Resource Remediation Handler
Handles AWS security issues like S3 bucket public access
"""
import logging
import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class AWSHandler:
    """Handles AWS resource remediation"""
    
    def __init__(self):
        self.s3_client = boto3.client('s3')
        self.s3_control_client = boto3.client('s3control')
    
    def remediate_s3_bucket(self, analysis):
        """
        Remediate S3 bucket security issues
        
        Args:
            analysis: OpenAI analysis result containing bucket details
            
        Returns:
            dict: Remediation result
        """
        try:
            details = analysis.get('details', {})
            bucket_name = details.get('bucket_name')
            action = details.get('action', 'make_private')
            
            if not bucket_name:
                return {
                    'success': False,
                    'error': 'Bucket name not found in analysis'
                }
            
            logger.info(f"Remediating S3 bucket: {bucket_name} (action: {action})")
            
            results = []
            
            # Block public access
            if action in ['make_private', 'block_public_access']:
                result = self._block_public_access(bucket_name)
                results.append(result)
            
            # Remove public ACLs
            if action in ['make_private', 'remove_public_acl']:
                result = self._remove_public_acl(bucket_name)
                results.append(result)
            
            # Enable encryption
            if action == 'enable_encryption':
                result = self._enable_encryption(bucket_name)
                results.append(result)
            
            # Compile results
            # Success if at least public access block succeeded
            public_access_success = any(r.get('action') == 'block_public_access' and r['success'] for r in results)
            success = public_access_success or all(r['success'] for r in results)
            message = '\n'.join(r['message'] for r in results)
            
            return {
                'success': success,
                'message': f"S3 Bucket Remediation for {bucket_name}:\n{message}",
                'bucket_name': bucket_name,
                'actions_taken': [r['action'] for r in results]
            }
            
        except Exception as e:
            logger.error(f"S3 remediation error: {str(e)}", exc_info=True)
            return {
                'success': False,
                'error': f'Failed to remediate S3 bucket: {str(e)}'
            }
    
    def _block_public_access(self, bucket_name):
        """Block all public access to S3 bucket"""
        try:
            self.s3_client.put_public_access_block(
                Bucket=bucket_name,
                PublicAccessBlockConfiguration={
                    'BlockPublicAcls': True,
                    'IgnorePublicAcls': True,
                    'BlockPublicPolicy': True,
                    'RestrictPublicBuckets': True
                }
            )
            logger.info(f"Successfully blocked public access for {bucket_name}")
            return {
                'success': True,
                'action': 'block_public_access',
                'message': f'✅ Blocked all public access to bucket'
            }
        except ClientError as e:
            logger.error(f"Failed to block public access: {str(e)}")
            return {
                'success': False,
                'action': 'block_public_access',
                'message': f'❌ Failed to block public access: {e.response["Error"]["Message"]}'
            }
    
    def _remove_public_acl(self, bucket_name):
        """Remove public ACLs from S3 bucket"""
        try:
            # Set bucket ACL to private
            self.s3_client.put_bucket_acl(
                Bucket=bucket_name,
                ACL='private'
            )
            logger.info(f"Successfully set private ACL for {bucket_name}")
            return {
                'success': True,
                'action': 'remove_public_acl',
                'message': f'✅ Set bucket ACL to private'
            }
        except ClientError as e:
            error_code = e.response['Error']['Code']
            # If ACLs are disabled, it's actually more secure - treat as success
            if error_code == 'AccessControlListNotSupported':
                logger.info(f"Bucket {bucket_name} has ACLs disabled (more secure)")
                return {
                    'success': True,
                    'action': 'remove_public_acl',
                    'message': f'ℹ️  Bucket has ACLs disabled (already secure, no action needed)'
                }
            logger.error(f"Failed to set private ACL: {str(e)}")
            return {
                'success': False,
                'action': 'remove_public_acl',
                'message': f'❌ Failed to set private ACL: {e.response["Error"]["Message"]}'
            }
    
    def _enable_encryption(self, bucket_name):
        """Enable default encryption for S3 bucket"""
        try:
            self.s3_client.put_bucket_encryption(
                Bucket=bucket_name,
                ServerSideEncryptionConfiguration={
                    'Rules': [
                        {
                            'ApplyServerSideEncryptionByDefault': {
                                'SSEAlgorithm': 'AES256'
                            },
                            'BucketKeyEnabled': True
                        }
                    ]
                }
            )
            logger.info(f"Successfully enabled encryption for {bucket_name}")
            return {
                'success': True,
                'action': 'enable_encryption',
                'message': f'✅ Enabled default encryption (AES256)'
            }
        except ClientError as e:
            logger.error(f"Failed to enable encryption: {str(e)}")
            return {
                'success': False,
                'action': 'enable_encryption',
                'message': f'❌ Failed to enable encryption: {e.response["Error"]["Message"]}'
            }
    
    def get_bucket_info(self, bucket_name):
        """
        Get current bucket configuration
        Useful for verification and logging
        """
        try:
            info = {}
            
            # Get public access block status
            try:
                response = self.s3_client.get_public_access_block(Bucket=bucket_name)
                info['public_access_block'] = response['PublicAccessBlockConfiguration']
            except ClientError:
                info['public_access_block'] = None
            
            # Get bucket ACL
            try:
                response = self.s3_client.get_bucket_acl(Bucket=bucket_name)
                info['acl'] = response['Grants']
            except ClientError:
                info['acl'] = None
            
            # Get encryption status
            try:
                response = self.s3_client.get_bucket_encryption(Bucket=bucket_name)
                info['encryption'] = response['ServerSideEncryptionConfiguration']
            except ClientError:
                info['encryption'] = None
            
            return info
            
        except Exception as e:
            logger.error(f"Failed to get bucket info: {str(e)}")
            return None

