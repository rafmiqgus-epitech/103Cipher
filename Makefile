SRCS = main.py

NAME = 103cipher

all: $(NAME)

$(NAME):
	@echo '"Compiling"...'
	@cp $(SRCS) $(NAME)
	@chmod 755 $(NAME)
	@echo "Done !"

clean:
	rm -f $(NAME)

re: fclean all
