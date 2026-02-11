import os
import json
import asyncio
import re  # 정규표현식을 위해 추가
import edge_tts
from crewai.tools import BaseTool

class EdgeTTSTool(BaseTool):
    name: str = "Edge TTS Generator"
    description: str = "Generates MP3 audio and SRT subtitles from a script. Input must be a JSON string of the script."

    def _run(self, script_json: str) -> str:
        return asyncio.run(self._generate_audio(script_json))

    def _clean_text(self, text):
        """이모지 및 불필요한 특수문자 제거, 한국어/영어/숫자/기본문장부호만 남김"""
        # 1. 대괄호 안의 내용 제거 (예: [숨을 헐떡이며]) -> 필요하면 주석 해제
        # text = re.sub(r'\[.*?\]', '', text)
        
        # 2. 이모지 및 특수문자 제거 (한글, 영어, 숫자, 공백, 마침표, 쉼표, 물음표, 느낌표만 허용)
        # ^ 기호는 '반대'를 의미함. 즉, 저 안에 없는 건 다 지워버림.
        text = re.sub(r'[^0-9a-zA-Z가-힣\s.,?!]', '', text)
        
        # 3. 다중 공백을 하나로 줄임
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    async def _generate_audio(self, script_json: str) -> str:
        try:
            # 1. JSON 파싱
            if isinstance(script_json, str):
                try:
                    scenes = json.loads(script_json)
                except:
                    scenes = [{"narration": script_json}]
            else:
                scenes = script_json

            # 2. 텍스트 전처리 (이모지 제거 + 호흡 추가)
            full_text = ""
            for scene in scenes:
                narration = scene.get('narration', '')
                
                # 이모지 삭제
                clean_narration = self._clean_text(narration)
                
                if clean_narration:
                    # 문장 끝에 마침표가 없으면 찍어줌 (호흡을 위해)
                    if not clean_narration.endswith(('.', '?', '!')):
                        clean_narration += "."
                    
                    # 장면 사이에는 쉼표와 공백을 추가해서 자연스럽게 쉬게 함
                    full_text += clean_narration + " " 

            print(f"\n[TTS Tool] Cleaned Text: {full_text[:50]}...")

            # 3. TTS 설정 (남자 어린이/소년 목소리)
            voice = "ko-KR-HyunSuNeural"
            
            # 속도 조절: 너무 빠르면 -5%, 너무 느리면 +0% 
            # 어린이 목소리는 원래 톤이 높고 빨라서 -5% 정도가 듣기 편함
            rate = "+5%" 
            
            output_file = "final_audio.mp3"
            subtitle_file = "subtitles.srt"
            
            output_path = os.path.join(os.getcwd(), output_file)
            sub_path = os.path.join(os.getcwd(), subtitle_file)

            # 4. 통신 객체 생성
            communicate = edge_tts.Communicate(full_text, voice, rate=rate)
            
            sub_data = []
            
            # 5. 스트리밍 및 파일 쓰기
            with open(output_path, "wb") as file:
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        file.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        sub_data.append({
                            "offset": chunk["offset"],
                            "duration": chunk["duration"],
                            "text": chunk["text"]
                        })

            # 6. SRT 파일 생성
            self._write_srt(sub_data, sub_path)

            return f"Success! Audio saved to: {output_path}, Subtitles saved to: {sub_path}"

        except Exception as e:
            return f"Error creating TTS: {str(e)}"

    def _write_srt(self, sub_data, path):
        """SRT 자막 생성 (이모지 없는 텍스트 기준)"""
        def format_time(ticks):
            seconds = ticks / 1e7
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            millis = int((seconds - int(seconds)) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

        with open(path, "w", encoding="utf-8") as f:
            current_sentence = []
            start_offset = 0
            idx = 1
            
            for word in sub_data:
                if not current_sentence:
                    start_offset = word['offset']
                
                current_sentence.append(word['text'])
                
                # 문장 호흡 조절: 구두점이 나오거나 글자수가 20자 넘어가면 자막 끊기
                # (쇼츠는 자막이 너무 길면 안 읽힘)
                text_len = len("".join(current_sentence))
                if word['text'].endswith(('.', '?', '!', ',', '~')) or text_len > 15:
                    end_offset = word['offset'] + word['duration']
                    text = " ".join(current_sentence)
                    
                    f.write(f"{idx}\n")
                    f.write(f"{format_time(start_offset)} --> {format_time(end_offset)}\n")
                    f.write(f"{text}\n\n")
                    
                    idx += 1
                    current_sentence = []
            
            if current_sentence:
                last_word = sub_data[-1]
                end_offset = last_word['offset'] + last_word['duration']
                text = " ".join(current_sentence)
                f.write(f"{idx}\n")
                f.write(f"{format_time(start_offset)} --> {format_time(end_offset)}\n")
                f.write(f"{text}\n\n")