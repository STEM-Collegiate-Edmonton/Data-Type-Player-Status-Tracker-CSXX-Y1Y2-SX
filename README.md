# Data Type Player Status Tracker

## Basic Premise

Create `main.py` in the `basic` directory. Your program will store and display the starting status of a video game player. Write your code as a series of statements in the file. Use `print()` to display information.

## Basic Requirements

### Player Variables

Create five variables for the player. Choose your own starting values.

- Store the player's name as a string.
- Store the player's level as an integer.
- Store the player's health as a float.
- Store the player's number of lives as an integer.
- Store whether the player has a key as a Boolean.

Use clear, descriptive `snake_case` names.

### Starting Status

Use the five variables in your `print()` statements to display the player's starting name, level, health, number of lives, and key status. Label the values so someone running the program can tell what each one means.

> Fully completing the Basic Requirements earns **16/20 marks, or 80%**.

## Basic Assessment — 16 Marks

| Assessment Item | Criteria | Marks |
|---|---|---:|
| Player Name | Stores the player's name as a string. | 2 |
| Player Level | Stores the player's level as an integer. | 2 |
| Player Health | Stores the player's health as a float. | 2 |
| Number of Lives | Stores the player's remaining lives as an integer. | 2 |
| Key Status | Stores whether the player has a key as a Boolean. | 2 |
| Variable Naming | Uses clear, descriptive `snake_case` names for the five variables. | 2 |
| Starting Status | Prints all five starting values from the variables with clear labels. | 4 |
|  | **Total** | **16** |

## Advanced Premise

Copy your completed Basic program into `main.py` in the `advanced` directory. Then update the same player variables and display the player's status again.

## Advanced Requirements

- After the program prints the starting status, reassign each of the five variables to a different value. Keep each variable's original data type.
- Print all five updated values from those variables. Label the updated status so it is easy to tell apart from the starting status.

## Advanced Assessment — 4 Marks

| Assessment Item | Criteria | Marks |
|---|---|---:|
| Reassigning Variables | After printing the starting status, assigns a different value of the same type to each of the five existing variables. | 2 |
| Updated Status | Prints all five reassigned values from the variables and clearly distinguishes the updated status from the starting status. | 2 |
|  | **Total** | **4** |

## Testing Before Submission
Use pytest to check your programs before submitting.

You can install `pytest` again for this project with:
```text
pip install pytest
```
You can run your project tests with
```text
pytest tests
```

To run one suite from the assignment folder, use `pytest tests/test_basic.py` for Basic or `pytest tests/test_advanced.py` for Advanced. Read the **RUBRIC** breakdown to see the marks for each criterion and the total for each suite.
