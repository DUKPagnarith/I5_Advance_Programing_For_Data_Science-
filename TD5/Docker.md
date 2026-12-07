# TD5: What Is Docker?

## What did I learn?

I learned that Docker is a platform for packaging and running applications in containers. A container keeps an application together with the libraries and settings it needs. This helps the application run more consistently on different computers and servers.

## Main Docker concepts

- **Dockerfile:** A text file with instructions for building an application image.
- **Image:** A packaged template containing the application and its required files.
- **Container:** A running instance created from an image. Containers are isolated from one another and usually share the host operating system’s kernel, so they are lighter than full virtual machines.
- **Registry:** A service for storing and sharing images, such as Docker Hub.

## Basic workflow

I can write a Dockerfile, build an image from it, and run a container from that image. For example:

```bash
docker build -t my-app .
docker run -p 8000:8000 my-app
```

The first command builds an image called `my-app`. The second starts a container and maps port 8000 so the application can receive connections through that port.

## My reflection

In my own words, Docker helps solve the problem of an application working on one computer but not another. By packaging the application and its dependencies in an image, it is easier to share a consistent setup for development and deployment. I also learned that an image is the package, while a container is the running application created from that package.
