# OpenCMIS maintenance fork

This fork publishes Maven artifacts under `com.iqdoq`. See [contributing](CONTRIBUTING.md), [security](SECURITY.md) and [upstream](https://github.com/kgs-software/chemistry-opencmis).

OpenCMIS is a collection of Java libraries, frameworks and tools around
the CMIS (Content Management Interoperability Services) specification.

OpenCMIS supports the specification versions

* CMIS 1.0 <http://docs.oasis-open.org/cmis/CMIS/v1.0/cmis-spec-v1.0.html>
* CMIS 1.1 <http://docs.oasis-open.org/cmis/CMIS/v1.1/CMIS-v1.1.html>

## Building OpenCMIS

Use Maven 3.9 and JDK 17 or 21. Run the full reactor from the repository root.

```sh
mvn -B clean install
```
