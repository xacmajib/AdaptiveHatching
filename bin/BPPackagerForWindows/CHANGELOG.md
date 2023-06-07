# Changelog
## [1.1.*]
### Added
+ [Minor] 'pack' command takes '--name' option which overrides BP name from the bpspec
+ [Minor] 'pack' command takes '--version' option which overrides BP version from the bpspec
+ [Minor] 'pack' command will pack BP files for the current platform if '--input' option points to a directory
+ [Minor] 'pack' command can read input BP specification following any of the supported XML schemas
### Changed
+ [Major] 'pack' command generates BP packages following http://schemas.materialise.com/BuildProcessor/2023/04/bpspec.xsd
+ [Minor] 'pack' command will use current directory if '--output' option is omitted
## [1.0.*]
Initial version.
