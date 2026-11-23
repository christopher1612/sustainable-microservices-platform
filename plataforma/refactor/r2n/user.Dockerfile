# user 0.4.7 rebuilt with the toolchain of the official image (Go 1.7 and the
# dependencies pinned in glide.lock). The build context holds user-src/ (upstream
# 0.4.7, with or without the R2 overlay) and deps.sh. The runtime stage keeps the
# official image and replaces only /user, so both arms run the same environment
# and a single /user process listens on port 80.
FROM golang:1.7 AS build
ENV GOPATH=/go CGO_ENABLED=0
COPY deps.sh /deps.sh
RUN sh /deps.sh
COPY user-src /go/src/github.com/microservices-demo/user
WORKDIR /go/src/github.com/microservices-demo/user
RUN go build -a -installsuffix cgo -o /user main.go

FROM weaveworksdemos/user:0.4.7
USER root
COPY --from=build /user /user
RUN chmod +x /user && chown myuser:mygroup /user && setcap 'cap_net_bind_service=+ep' /user
USER myuser
