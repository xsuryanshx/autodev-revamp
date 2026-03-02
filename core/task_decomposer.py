"""Task decomposition for AutoDev."""
import uuid
import logging

logger = logging.getLogger(__name__)


class TaskDecomposer:
    """Decompose GitHub issues into features and subtasks."""
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client
    
    def decompose(self, issue: dict) -> dict:
        """Decompose issue into features and subtasks.
        
        Args:
            issue: GitHub issue dict with title, body, labels
            
        Returns:
            dict with 'features' list, each having 'id', 'name', 'subtasks'
        """
        title = issue.get('title', '')
        body = issue.get('body', '')
        labels = issue.get('labels', [])
        
        # Simple rule-based decomposition
        # In production, use LLM for smarter decomposition
        features = []
        
        # Check for explicitly mentioned features in body
        feature_keywords = ['feature', 'add', 'implement', 'create', 'support']
        
        if any(kw in title.lower() for kw in feature_keywords):
            # Single feature from title
            features.append({
                'id': f'feat_{uuid.uuid4().hex[:8]}',
                'name': title,
                'description': body or title,
                'subtasks': self._extract_subtasks(body)
            })
        else:
            # Bug or single change
            features.append({
                'id': f'fix_{uuid.uuid4().hex[:8]}',
                'name': title,
                'description': body or title,
                'subtasks': self._extract_subtasks(body)
            })
        
        # If no subtasks extracted, create default
        for feature in features:
            if not feature['subtasks']:
                feature['subtasks'] = [
                    {'id': f"{feature['id']}_task_1", 'description': 'Implement the feature'}
                ]
        
        return {
            'issue_title': title,
            'issue_body': body,
            'features': features
        }
    
    def _extract_subtasks(self, body: str) -> list:
        """Extract subtasks from issue body."""
        subtasks = []
        
        # Look for checkbox lists
        lines = body.split('\n')
        for i, line in enumerate(lines):
            if '- [ ]' in line or '- [x]' in line:
                task = line.replace('- [ ]', '').replace('- [x]', '').strip()
                if task:
                    subtasks.append({
                        'id': f'task_{i+1}',
                        'description': task
                    })
        
        # If no checkboxes, split by sentences
        if not subtasks and body:
            sentences = [s.strip() for s in body.split('.') if s.strip()]
            for i, sentence in enumerate(sentences[:5]):  # Max 5
                if len(sentence) > 20:  # Skip too short
                    subtasks.append({
                        'id': f'task_{i+1}',
                        'description': sentence
                    })
        
        return subtasks
