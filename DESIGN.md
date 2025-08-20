# Design Info for Transcription and Blog Service

This document outlines the architecture and design decisions for a Django-based application consisting of two main services: transcription and blog functionality.

## Blog Service

The blog service provides AI-powered content optimization tools for blog creators.

### Core Features
- **AI Title Generation**: Generate optimized blog titles using OpenAI GPT models
- **SEO Optimization**: Automated SEO descriptions and keyword suggestions
- **Tone Customization**: Support for different writing tones (formal, casual, clickbait) to generate titles

### Models Structure
Currently focused on content generation rather than storage:
- Uses external AI agents for processing
- No persistent blog models (stateless design)
- Relies on user authentication for access control

### API Endpoints
```
POST /api/v1/blog/suggest/
- Generates optimized titles, SEO descriptions, and keywords
- Requires authentication
- Supports two processing modes: fast (agent_1) and deep analysis (agent_2)
```

### AI Agents Architecture
- **Agent 1 (Fast Mode)**: Single API call, moderate token usage, high accuracy
- **Agent 2 (Deep Think Mode)**: Multi-step processing with chunking, very high accuracy, higher cost
- **Content Chunking**: Intelligent text splitting with overlap for large content analysis
- **JSON Repair**: Robust JSON parsing and fixing for AI responses

## Transcription Service

The transcription service handles audio/video file processing and speech-to-text conversion with real-time streaming capabilities.

### Core Features
- **Multi-format Support**: Audio/video file uploads and URL downloads
- **Real-time Streaming**: Server-Sent Events (SSE) for live progress updates
- **Chunked Processing**: Intelligent audio segmentation for optimal transcription
- **Speaker Identification**: Placeholder for future speaker diarization
- **Word-level Timestamps**: Precise timing information for each transcribed word

### Models Structure
```python
class Transcription(models.Model):
    task_id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    status = models.CharField(max_length=20, default="pending")
    audio_file = models.FileField(upload_to="transcriptions/")
    partial_transcript = models.JSONField(default=list)  # For real-time updates
    final_transcript = models.JSONField(default=list)    # Complete results
    language = models.CharField(max_length=10)
    duration_sec = models.IntegerField()
    speakers = models.JSONField(default=list)            # Speaker diarization data
    confidence = models.FloatField()
    error_message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
```

### API Endpoints
```
POST /api/v1/transcribe/
- Accepts file upload or URL
- Returns task_id immediately
- Status: 202 ACCEPTED

GET /api/v1/transcribe/{task_id}/stream
- Server-Sent Events stream
- Real-time progress updates
- Final structured results
```

### Processing Pipeline
1. **File Handling**: Upload validation or URL download
2. **Task Creation**: Database entry with pending status
3. **Background Processing**: Celery task queue
4. **Audio Chunking**: Split into manageable segments
5. **OpenAI Whisper Integration**: Transcription with word-level timestamps
6. **Real-time Updates**: Streaming partial results via SSE
7. **Final Assembly**: Complete transcript with metadata

## Authentication

### Authentication Strategy
- **JWT Token Authentication**: Using Django REST Framework SimpleJWT
- **Token Lifecycle Management**: Access, refresh, and verification endpoints
- **Stateless Design**: No session dependencies

### Security Features
- Token-based authentication for API access
- Permission classes for protected endpoints
- Request validation and serialization
- Secure file handling with proper naming conventions

### Endpoints
```
POST /api/token/          # Obtain token pair
POST /api/token/refresh/  # Refresh access token  
POST /api/token/verify/   # Verify token validity
```

### Access Control
- **Blog Service**: Requires authentication (`IsAuthenticated`)
- **Transcription Service**: Currently open (no auth specified)
- **Admin Panel**: Standard Django admin authentication

## Exception Handling

### Error Management Strategy
- **Centralized Error Responses**: Consistent JSON error format across all endpoints
- **Status Code Mapping**: Appropriate HTTP status codes for different error types
- **Graceful Degradation**: Fallback mechanisms for external service failures

### Error Response Format
```json
{
    "status": "error|warning|success",
    "message": "Human-readable error description"
}
```

### Error Categories
1. **Validation Errors**: 400 Bad Request with specific field messages
2. **Authentication Errors**: 401/403 with appropriate messages  
3. **Processing Errors**: 500 Internal Server Error with error details
4. **External Service Errors**: Handled gracefully with user-friendly messages
5. **File Processing Errors**: Specific handling for upload/download failures

### Transcription-Specific Error Handling
- **Download Failures**: URL accessibility validation
- **Processing Failures**: Celery task error capture and database updates
- **Streaming Errors**: SSE error events for client notification

## Background Tasks

### Celery Integration
- **Task Queue**: Redis/RabbitMQ backend for reliable task processing
- **Async Processing**: Non-blocking transcription operations
- **Task Monitoring**: Database status tracking throughout processing lifecycle

### Task Architecture
```python
@shared_task
def transcribe_audio(task_id):
    # Chunked audio processing
    # OpenAI Whisper API integration  
    # Real-time status updates
    # Error handling and recovery
```

### Processing Features
- **Audio Segmentation**: Configurable chunk length for optimal processing
- **Progressive Updates**: Real-time partial transcript streaming
- **Language Detection**: Automatic language identification
- **Cleanup Operations**: Temporary file management
- **Error Recovery**: Robust exception handling with database state management

## Why Choose This Design

### Architectural Benefits

1. **Separation of Concerns**: Clear service boundaries between blog and transcription functionality
2. **Scalability**: Async processing with Celery allows handling multiple concurrent transcriptions
3. **Real-time Experience**: SSE streaming provides immediate user feedback
4. **Stateless AI Integration**: Blog service focuses on processing rather than storage
5. **Flexibility**: Multiple AI agent modes for different accuracy/cost trade-offs

### Technology Choices

1. **Django REST Framework**: Robust API development with built-in authentication
2. **Celery**: Proven async task processing with monitoring capabilities  
3. **OpenAI Integration**: State-of-the-art AI models for both transcription and content generation
4. **Server-Sent Events**: Efficient real-time updates without WebSocket complexity
5. **JWT Authentication**: Scalable, stateless authentication suitable for API-first design

### Design Trade-offs

**Pros:**
- High performance with chunked processing
- Real-time user feedback
- Modular, maintainable codebase
- Cost-effective AI usage patterns
- Robust error handling
