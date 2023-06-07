# Overview

This tool can perform these actions which may be useful during a BP development:
- Verify the model files
- Remove existing profiles
- Publish updated BP files

# Developing build processors

## Setting up a BP repository for Profile Service running inside a Docker container

1. Set up a BP repository directory on the host system.
1. Make BP repository directory available to Profile Service either in your docker-compose YAML
   or when creating a container from a Profile Service image:
   ```yaml
   environment:
     - BuildProcessorRepository__Directory=/app/BuildProcessors
     - DatabaseSettings__ConnectionString=mongodb://db:27017
     - NServiceBus__ConnectionString=host=rabbitmq;port=5672;username=${RABBITMQ_USER};password=${RABBITMQ_PASSWORD}
   volumes:
     - <BP_REPOSITORY_DIRECTORY>:/app/BuildProcessors
   ```
1. Make BP repository visible to BP Hub service if you plan to upload BP-Packs:
   ```yaml
   environment:
     - BuildProcessorRepository__Directory=/app/BuildProcessors
   volumes:
     - <BP_REPOSITORY_DIRECTORY>:/app/BuildProcessors
   ```
1. Configure ParameterModelTool by modifying its *appseettings.json*:
   * Specify the path to BP repository in *Directory* property in *BuildProcessorRepository* section.
   * Configure *ConnectionString* property in *NServiceBus* section,
     for example: host=localhost;port=5672;username=${RABBITMQ_USER};password=${RABBITMQ_PASSWORD}

You can also pass a configuration without modifying *appseettings.json*, for example:
```
ParameterModelTool [config:NServiceBus:ConnectionString=<VALUE>] remove SLM-1-0-0
```

## Updating BP files

Normally you should see the updates in the Profile Editor after refreshing the page (`F5` for Chrome and Edge).
Sometimes a hard refresh might be needed (`Ctrl + F5` for Chrome and Edge).

However, certain updates to the models may render existing profiles invalid.
In such case, remove them before publishing the updated models, for example:
```
ParameterModelTool remove SLM-1-0-0
```

Publish updated BP files:
```
ParameterModelTool publish --id SLM-1-0-0 c:\Dev\SLM\Binaries
```

Finally refresh the Profile Editor page in your browser to see the changes.

## Glossary

- BP - Build Processor
