set DTC_COMMAND=
set DOCKER_CONTAINER=doctool:v3.5.0.3
if not "%1" == "" (
  set DTC_COMMAND=-c "doctoolchain . %1 %2 %3 %4 %5 %6 %7 %8 %9 -PinputPath=/project/src/docs/ -PmainConfigFile=docToolchain.groovy && exit"
)


docker run --rm --network none -e JAVA_TOOL_OPTIONS="-Dplantuml.include.path=\"/project/src/docs/arc42/chapters\""  --entrypoint /bin/bash -it -v %cd%:/project %DOCKER_CONTAINER% %DTC_COMMAND%

