def generate_conversation_id(user1: str, user2: str) -> str:
    """
    Generates a deterministic unique conversation_id as sort(sender, receiver).
    Example: 'arun', 'rahul' -> 'arun_rahul'
             'rahul', 'arun' -> 'arun_rahul'
    """
    u1 = user1.strip().lower()
    u2 = user2.strip().lower()
    sorted_users = sorted([u1, u2])
    return f"{sorted_users[0]}_{sorted_users[1]}"
