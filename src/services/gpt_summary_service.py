#!/usr/bin/env python3
"""
GPT-4 Mini API Integration Service for Conversation Summaries
"""

import openai
import logging
from typing import Optional, Dict, Any
from config import Config

logger = logging.getLogger(__name__)

class GPTSummaryService:
    """Service for generating conversation summaries using GPT-4 Mini"""
    
    def __init__(self, api_key: str = None):
        """Initialize the GPT service"""
        self.api_key = api_key or Config.OPENAI_API_KEY
        if not self.api_key:
            logger.warning("OpenAI API key not provided. Summary generation will be disabled.")
            self.enabled = False
        else:
            # Set the API key for the older OpenAI package version
            openai.api_key = self.api_key
            self.enabled = True
            logger.info("GPT Summary Service initialized successfully")
    
    def generate_conversation_summary(self, transcript: str, call_metadata: Dict[str, Any] = None) -> Optional[str]:
        """
        Generate a conversation summary using GPT-4 Mini
        
        Args:
            transcript: The call transcript text
            call_metadata: Additional call information (duration, sentiment, etc.)
            
        Returns:
            Generated summary or None if failed
        """
        if not self.enabled:
            logger.warning("GPT Summary Service is disabled - no API key provided")
            return None
        
        if not transcript or not transcript.strip():
            logger.warning("Empty transcript provided for summary generation")
            return None
        
        try:
            # Prepare the prompt for GPT-4 Mini
            prompt = self._create_summary_prompt(transcript, call_metadata)
            
            # Call GPT-4 Mini API
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",  # Using GPT-3.5 Turbo for cost efficiency
                messages=[
                    {
                        "role": "system",
                        "content": "You are an AI assistant that creates concise, professional summaries of phone call conversations. Focus on key points, outcomes, and action items."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=300,  # Limit tokens for concise summaries
                temperature=0.3,  # Lower temperature for more consistent summaries
                top_p=0.9
            )
            
            summary = response.choices[0].message.content.strip()
            logger.info(f"Successfully generated conversation summary ({len(summary)} characters)")
            return summary
            
        except openai.AuthenticationError:
            logger.error("OpenAI API authentication failed. Check your API key.")
            return None
        except openai.RateLimitError:
            logger.error("OpenAI API rate limit exceeded. Please try again later.")
            return None
        except openai.APIError as e:
            logger.error(f"OpenAI API error: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error generating summary: {e}")
            return None
    
    def _create_summary_prompt(self, transcript: str, call_metadata: Dict[str, Any] = None) -> str:
        """Create a structured prompt for summary generation"""
        
        # Extract key information from metadata
        metadata_info = ""
        if call_metadata:
            duration = call_metadata.get('duration', 0)
            sentiment = call_metadata.get('sentiment', 'Unknown')
            call_type = call_metadata.get('call_type', 'phone_call')
            successful = call_metadata.get('successful', False)
            
            metadata_info = f"""
Call Information:
- Duration: {duration} seconds
- Sentiment: {sentiment}
- Call Type: {call_type}
- Successful: {'Yes' if successful else 'No'}
"""
        
        prompt = f"""Please provide a concise summary of the following phone call conversation. Focus on:

1. **Purpose**: What was the main reason for the call?
2. **Key Points**: What were the important topics discussed?
3. **Outcome**: What was resolved or decided?
4. **Action Items**: Any follow-up actions or next steps?
5. **Customer Information**: Any personal details collected?

{metadata_info}

Call Transcript:
{transcript}

Please provide a professional summary in 2-3 sentences that captures the essence of this conversation:"""

        return prompt
    
    def generate_batch_summaries(self, calls_data: list) -> Dict[str, str]:
        """
        Generate summaries for multiple calls
        
        Args:
            calls_data: List of call dictionaries with transcript and metadata
            
        Returns:
            Dictionary mapping call_id to summary
        """
        summaries = {}
        
        if not self.enabled:
            logger.warning("GPT Summary Service is disabled - cannot generate batch summaries")
            return summaries
        
        logger.info(f"Generating summaries for {len(calls_data)} calls")
        
        for call_data in calls_data:
            call_id = call_data.get('call_id')
            transcript = call_data.get('transcript', '')
            
            if not call_id or not transcript:
                logger.warning(f"Skipping call {call_id} - missing transcript")
                continue
            
            # Extract metadata for this call
            metadata = {
                'duration': call_data.get('duration', 0),
                'sentiment': call_data.get('sentiment', 'Unknown'),
                'call_type': call_data.get('call_type', 'phone_call'),
                'successful': call_data.get('successful', False),
                'from_number': call_data.get('from_number', ''),
                'to_number': call_data.get('to_number', '')
            }
            
            summary = self.generate_conversation_summary(transcript, metadata)
            if summary:
                summaries[call_id] = summary
            else:
                logger.warning(f"Failed to generate summary for call {call_id}")
        
        logger.info(f"Successfully generated {len(summaries)} summaries out of {len(calls_data)} calls")
        return summaries
    
    def test_connection(self) -> Dict[str, Any]:
        """Test the GPT API connection"""
        if not self.enabled:
            return {
                "enabled": False,
                "error": "OpenAI API key not provided"
            }
        
        try:
            # Test with a simple prompt
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "user",
                        "content": "Hello, this is a test message. Please respond with 'Connection successful'."
                    }
                ],
                max_tokens=10,
                temperature=0
            )
            
            return {
                "enabled": True,
                "connection": "successful",
                "model": "gpt-3.5-turbo",
                "response": response.choices[0].message.content.strip()
            }
            
        except Exception as e:
            return {
                "enabled": True,
                "connection": "failed",
                "error": str(e)
            }

# Global instance
gpt_summary_service = GPTSummaryService()
