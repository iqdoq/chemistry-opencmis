## ADDED Requirements

### Requirement: xml fault text
The project SHALL preserve XML 1.0 characters and substitute a space for each invalid code point.

#### Scenario: A fault contains Unknown repository ABCxyz09 followed by a NUL and a supplementary character
- **WHEN** a fault contains Unknown repository ABCxyz09 followed by a NUL and a supplementary character
- **THEN** the text is unchanged except for one space replacing the NUL
