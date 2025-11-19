"""Self-healing code assistant that generates and tests code."""

import os
import subprocess
import re
import json
import sys
from typing import Dict, List, Optional
from openai import OpenAI
from src.chat.config import OPENAI_BASE_URL, OPENAI_API_KEY, MODEL_NAME
from src.utils.metrics_logger import MetricsLogger


class CodeAssistant:
    """Generates code, executes tests, and fixes errors iteratively."""
    
    def __init__(self, work_dir: str = "generated_code"):
        """
        Initialize code assistant.
        
        Args:
            work_dir: Directory to store generated code
        """
        self.work_dir = work_dir
        os.makedirs(work_dir, exist_ok=True)
        
        self.client = OpenAI(
            base_url=OPENAI_BASE_URL,
            api_key=OPENAI_API_KEY
        )
        
        self.attempts_log = []
        self.metrics_logger = MetricsLogger()
    
    def _extract_code_blocks(self, text: str) -> List[Dict]:
        """
        Extract code blocks from LLM response.
        
        Args:
            text: Response text
            
        Returns:
            List of code blocks with language and content
        """
        code_blocks = []
        
        # Pattern for markdown code blocks
        pattern = r'```(\w+)?\n(.*?)```'
        matches = re.finditer(pattern, text, re.DOTALL)
        
        for match in matches:
            language = match.group(1) or "text"
            code = match.group(2).strip()
            code_blocks.append({
                "language": language,
                "code": code
            })
        
        # If no code blocks found, treat entire response as code
        if not code_blocks:
            code_blocks.append({
                "language": "python",
                "code": text.strip()
            })
        
        return code_blocks
    
    def _write_code_to_file(self, code: str, language: str, filename: str = None) -> str:
        """
        Write code to a file.
        
        Args:
            code: Code content
            language: Programming language
            filename: Optional filename (auto-generated if not provided)
            
        Returns:
            Path to written file
        """
        # Map language to extension
        ext_map = {
            "python": ".py",
            "rust": ".rs",
            "javascript": ".js",
            "typescript": ".ts",
            "java": ".java",
            "go": ".go",
            "cpp": ".cpp",
            "c": ".c"
        }
        
        extension = ext_map.get(language.lower(), ".txt")
        
        if filename is None:
            filename = f"code{extension}"
        elif not filename.endswith(extension):
            filename += extension
        
        filepath = os.path.join(self.work_dir, filename)
        
        with open(filepath, 'w') as f:
            f.write(code)
        
        return filepath
    
    def _run_tests(self, filepath: str, language: str) -> Dict:
        """
        Run tests for generated code.
        
        Args:
            filepath: Path to code file
            language: Programming language
            
        Returns:
            Dictionary with test results
        """
        result = {
            "success": False,
            "output": "",
            "error": "",
            "exit_code": 0
        }
        
        # Since we run subprocess with cwd=self.work_dir, we need the filename relative to that
        filename = os.path.basename(filepath)
        
        try:
            if language.lower() == "python":
                # Run pytest or python directly
                python_executable = sys.executable
                if os.path.exists(os.path.join(self.work_dir, "test_code.py")):
                    cmd = [python_executable, "-m", "pytest", "test_code.py", "-v"]
                else:
                    cmd = [python_executable, filename]
                
                process = subprocess.run(
                    cmd,
                    cwd=self.work_dir,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                result["exit_code"] = process.returncode
                result["output"] = process.stdout
                result["error"] = process.stderr
                result["success"] = process.returncode == 0
            
            elif language.lower() == "rust":
                # Run cargo test
                cmd = ["cargo", "test"]
                process = subprocess.run(
                    cmd,
                    cwd=self.work_dir,
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                result["exit_code"] = process.returncode
                result["output"] = process.stdout
                result["error"] = process.stderr
                result["success"] = process.returncode == 0
            
            else:
                result["error"] = f"Testing not implemented for {language}"
        
        except subprocess.TimeoutExpired:
            result["error"] = "Test execution timed out"
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def generate_and_test(self, task: str, max_attempts: int = 3) -> Dict:
        """
        Generate code for a task and test it, retrying on failure.
        
        Args:
            task: Natural language coding task
            max_attempts: Maximum number of attempts
            
        Returns:
            Dictionary with final result and attempt logs
        """
        self.attempts_log = []
        error_history = []
        
        print("\n" + "="*70)
        print("🤖 SELF-HEALING CODE ASSISTANT")
        print("="*70)
        print(f"\n📝 Task: {task}\n")
        
        for attempt in range(1, max_attempts + 1):
            print("="*70)
            print(f"🔄 ATTEMPT {attempt}/{max_attempts}")
            print("="*70)
            
            # Build prompt
            prompt = f"""Write code to solve this task: {task}

"""
            
            if error_history:
                prompt += f"""⚠️ Previous attempts failed with these errors:
{json.dumps(error_history[-1], indent=2)}

🔧 Please analyze the errors carefully and fix the code. Common issues:
- Missing imports
- Incorrect function signatures
- Edge cases not handled
- Test assertions wrong

"""
            
            prompt += """
Requirements:
1. Provide COMPLETE, runnable code
2. Include proper error handling
3. Add test cases or assertions
4. Use clear variable names
5. Add brief comments for complex logic

If writing Python, structure as:
```python
# Your implementation here

# Test cases
if __name__ == "__main__":
    # test code
    assert ...
    print("All tests passed!")
```"""
            
            # Generate code with streaming
            print("\n💭 Generating code...")
            print("-" * 70)
            
            response = self.client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": "You are an expert programmer who writes clean, correct, well-tested code."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                stream=True
            )
            
            # Stream the response
            generated_text = ""
            for chunk in response:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    print(content, end="", flush=True)
                    generated_text += content
            
            print("\n" + "-" * 70)
            print("✓ Code generation complete")
            
            # Extract code blocks
            code_blocks = self._extract_code_blocks(generated_text)
            
            if not code_blocks:
                print("\n❌ No code blocks found in response")
                error_history.append({
                    "attempt": attempt,
                    "error": "No code blocks found in response"
                })
                continue
            
            # Write code to file
            main_code = code_blocks[0]
            filepath = self._write_code_to_file(
                main_code["code"],
                main_code["language"],
                "code" if attempt == 1 else f"code_attempt_{attempt}"
            )
            
            print(f"\n💾 Code written to: {filepath}")
            print(f"📋 Language: {main_code['language']}")
            print(f"📏 Lines of code: {len(main_code['code'].splitlines())}")
            
            # Run tests
            print(f"\n🧪 Running tests...")
            test_result = self._run_tests(filepath, main_code["language"])
            
            # Log attempt
            attempt_log = {
                "attempt": attempt,
                "code": main_code["code"][:500] + "..." if len(main_code["code"]) > 500 else main_code["code"],
                "language": main_code["language"],
                "filepath": filepath,
                "test_result": test_result
            }
            self.attempts_log.append(attempt_log)
            
            if test_result["success"]:
                print("\n" + "="*70)
                print("✅ TESTS PASSED!")
                print("="*70)
                if test_result['output']:
                    print(f"\n📊 Test Output:")
                    print("-" * 70)
                    print(test_result['output'])
                    print("-" * 70)
                
                print(f"\n🎉 Success after {attempt} attempt(s)!")
                print(f"📁 Final code saved to: {filepath}")
                
                # Log metrics for dashboard
                self.metrics_logger.log_code_assistant_metrics({
                    "success": True,
                    "attempts": attempt,
                    "language": main_code["language"]
                })
                
                return {
                    "success": True,
                    "attempts": attempt,
                    "filepath": filepath,
                    "attempts_log": self.attempts_log
                }
            else:
                print("\n" + "="*70)
                print("❌ TESTS FAILED")
                print("="*70)
                
                print("\n🔍 Error Details:")
                print("-" * 70)
                if test_result['error']:
                    print(test_result['error'])
                if test_result['output']:
                    print("\nOutput:")
                    print(test_result['output'])
                print("-" * 70)
                
                error_history.append({
                    "attempt": attempt,
                    "error": test_result["error"],
                    "output": test_result["output"]
                })
                
                if attempt < max_attempts:
                    print(f"\n🔧 Retrying with error feedback...\n")
        
        # All attempts failed
        print("\n" + "="*70)
        print("❌ ALL ATTEMPTS FAILED")
        print("="*70)
        print(f"\n💔 Could not generate working code after {max_attempts} attempts")
        print("\n📋 Summary of attempts:")
        for i, log in enumerate(self.attempts_log, 1):
            print(f"\n  Attempt {i}:")
            print(f"    Language: {log['language']}")
            print(f"    File: {log['filepath']}")
            print(f"    Result: {'✅ Passed' if log['test_result']['success'] else '❌ Failed'}")
        
        # Log failure metrics for dashboard
        last_language = self.attempts_log[-1]["language"] if self.attempts_log else "unknown"
        self.metrics_logger.log_code_assistant_metrics({
            "success": False,
            "attempts": max_attempts,
            "language": last_language
        })
        
        return {
            "success": False,
            "attempts": max_attempts,
            "attempts_log": self.attempts_log,
            "final_errors": error_history
        }
