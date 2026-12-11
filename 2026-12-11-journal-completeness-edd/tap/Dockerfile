# The dev tap broker image: the stock RabbitMQ with the tap's conf and the
# dev-vhost definitions baked in, as gwbase's dev-rabbit image is built.
# Build context is this folder; run.sh renders definitions.json first.
FROM rabbitmq:4.1.8-management
COPY rabbitmq.conf /etc/rabbitmq/rabbitmq.conf
COPY definitions.json /etc/rabbitmq/definitions.json
