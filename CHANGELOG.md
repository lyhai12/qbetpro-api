# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

<!-- New changes go on top. But below these comments. -->

<!-- We can track changes from Git logs, so why we needs this file? 

Guiding Principles
- Changelogs are for humans, not machines.
- There should be an entry for every single version.
- The same types of changes should be grouped.
- Versions and sections should be linkable.
- The latest version comes first.
- The release date of each version should be displayed.
- Mention whether you follow Semantic Versioning.

Types of changes
- `Added` for new features.
- `Changed` for changes in existing functionality.
- `Deprecated` for soon-to-be removed features.
- `Removed` for now removed features.
- `Fixed` for any bug fixes.
- `Security` in case of vulnerabilities.

-->

## [Unreleased](https://github.com/ShegApps/qbetpro-api)

### Added
- System jackpots that get created automatically
- Lottery algorithm to start picking from max winners or min winners
- Unclaimed wins for cashiers
- Redeemer and Canceller user record
- Spin game
- Dynamic game rules 

### Changed
- Password validation restricted to only length

### Fixed
- Max net calculation error
- Handle not found user error on login

## [0.1.0](https://github.com/ShegApps/qbetpro-api/releases/tag/v0.1.0) - 2024-02-11

### Added
- First working version
- Authentication and Authorization
- Multi-tenancy
- Statistics
- Betting system main functionalities
- Jackpots
- Keno game and risk management algorithm
- Concurrent game tasks with celery
- Async tasks with celery
- Exporting monitoring data
- Containerization with docker and docker-compose
- Build and production configs