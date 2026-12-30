# The server is built before (`just package`): the image only carries it. It needs glibc 2.42.
FROM docker.io/library/ubuntu:26.04
WORKDIR /app
COPY canvas page.html skill.md ./
COPY components components
COPY ui.out ui.out
# The frames live in the volume mounted at /app/frames.
CMD ["./canvas"]
