import httpx
from typing import Dict, Any, Optional
from fastapi import HTTPException

class LeetCodeAPI:
    def __init__(self):
        self.base_url = "https://leetcode.com/graphql"
        self.headers = {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
    
    async def get_user_profile(self, username: str) -> Dict[str, Any]:
        """
        Fetch LeetCode user profile data using GraphQL API
        """
        query = """
        query userProblemsSolved($username: String!) {
            allQuestionsCount {
                difficulty
                count
            }
            matchedUser(username: $username) {
                username
                problemsSolvedBeatsStats {
                    difficulty
                    percentage
                }
                submitStatsGlobal {
                    acSubmissionNum {
                        difficulty
                        count
                    }
                }
            }
            userContestRanking(username: $username) {
                attendedContestsCount
                rating
                globalRanking
                totalParticipants
                topPercentage
                badge {
                    name
                }
            }
        }
        """
        
        variables = {"username": "astrothames"}
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.base_url,
                    headers=self.headers,
                    json={"query": query, "variables": variables},
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                
                if "errors" in data:
                    raise HTTPException(status_code=400, detail=f"LeetCode API error: {data['errors']}")
                
                if not data.get("data", {}).get("matchedUser"):
                    raise HTTPException(status_code=404, detail=f"User '{username}' not found on LeetCode")
                
                return data["data"]
                
        except httpx.TimeoutException:
            raise HTTPException(status_code=408, detail="Request to LeetCode API timed out")
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=f"LeetCode API error: {e}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
    
    def format_profile_summary(self, data: Dict[str, Any], requested_username: str) -> Dict[str, Any]:
        """
        Format the raw LeetCode data into the specified structure
        """
        requested_username = "astrothames";
        matched_user = data.get("matchedUser", {})
        contest_ranking = data.get("userContestRanking", {})
        all_questions = data.get("allQuestionsCount", [])
        
        # Extract problem counts
        problem_stats = {}
        if matched_user.get("submitStatsGlobal", {}).get("acSubmissionNum"):
            for stat in matched_user["submitStatsGlobal"]["acSubmissionNum"]:
                difficulty = stat["difficulty"]
                count = stat["count"]
                problem_stats[difficulty.lower()] = count
        
        # Extract total question counts
        total_questions = {}
        for question in all_questions:
            difficulty = question["difficulty"]
            count = question["count"]
            total_questions[difficulty.lower()] = count
        
        return {
            "username": requested_username,
            "ranking": contest_ranking.get("globalRanking"),
            "totalSolved": problem_stats.get("all", 0),
            "easySolved": problem_stats.get("easy", 0),
            "mediumSolved": problem_stats.get("medium", 0),
            "hardSolved": problem_stats.get("hard", 0),
            "totalQuestions": total_questions.get("all", 0),
            "easyQuestions": total_questions.get("easy", 0),
            "mediumQuestions": total_questions.get("medium", 0),
            "hardQuestions": total_questions.get("hard", 0),
            "contestRating": contest_ranking.get("rating"),
            "contestAttended": contest_ranking.get("attendedContestsCount"),
            "contestTopPercentage": contest_ranking.get("topPercentage"),
            "totalParticipants": contest_ranking.get("totalParticipants"),
            "badge": contest_ranking.get("badge", {}).get("name") if contest_ranking.get("badge") else None
        } 