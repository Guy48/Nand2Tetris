"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing

CLASS_TABLES = 0
SUBROUTINE_TABLES = 1

TYPE_INDEX = 0
VAR_COUNT_INDEX = 1

class SymbolTable:
    """A symbol table that associates names with information needed for Jack
    compilation: type, kind and running index. The symbol table has two nested
    scopes (class/subroutine).
    """

    def __init__(self) -> None:
        """Creates a new empty symbol table."""
        self.tables = [{},{}]
        self.tables[CLASS_TABLES] = self.class_table = {
            "static": {},
            "field": {}
        }

    def print_tables(self) -> None:
        """Prints the class and subroutine tables."""
        print("Class Table:")
        for kind in self.tables[CLASS_TABLES]:
            print(f"{kind}: {self.tables[CLASS_TABLES][kind]}")
        print("Subroutine Table:")
        for kind in self.tables[SUBROUTINE_TABLES]:
            print(f"{kind}: {self.tables[SUBROUTINE_TABLES][kind]}")

    def start_subroutine(self) -> None:
        """Starts a new subroutine scope (i.e., resets the subroutine's 
        symbol table).
        """
        self.tables[SUBROUTINE_TABLES] = {
            "arg": {},
            "var": {}
        }

    def define(self, name: str, type: str, kind: str) -> None:
        """Defines a new identifier of a given name, type and kind and assigns 
        it a running index. "STATIC" and "FIELD" identifiers have a class scope, 
        while "ARG" and "VAR" identifiers have a subroutine scope.

        Args:
            name (str): the name of the new identifier.
            type (str): the type of the new identifier.
            kind (str): the kind of the new identifier, can be:
            "STATIC", "FIELD", "ARG", "VAR".
        """
        self.__get_kind_list(kind)[name] = [type, self.var_count(kind)]
        

    def var_count(self, kind: str) -> int:
        """
        Args:
            kind (str): can be "STATIC", "FIELD", "ARG", "VAR".

        Returns:
            int: the number of variables of the given kind already defined in 
            the current scope.
        """
        return len(self.__get_kind_list(kind))
        

    def kind_of(self, name: str) -> str:
        """
        Args:
            name (str): name of an identifier.

        Returns:
            str: the kind of the named identifier in the current scope, or None
            if the identifier is unknown in the current scope.
        """
        for table in self.tables:
            for kind in table:
                if name in table[kind]:
                    return kind
        return None

    def type_of(self, name: str) -> str:
        """
        Args:
            name (str):  name of an identifier.

        Returns:
            str: the type of the named identifier in the current scope.
        """
        return self.__get_kind_list(self.kind_of(name))[name][TYPE_INDEX]

    def index_of(self, name: str) -> int:
        """
        Args:
            name (str):  name of an identifier.

        Returns:
            int: the index assigned to the named identifier.
        """
        return self.__get_kind_list(self.kind_of(name))[name][VAR_COUNT_INDEX]

    def __get_kind_list(self, kind: str) -> typing.Dict[str, typing.List[str]]:
        """
        Args:
            kind (str): can be "STATIC", "FIELD", "ARG", "VAR".

        Returns:
            typing.Dict[str, typing.List[str]]: the table of the given kind.
        """
        if kind in self.tables[CLASS_TABLES]:
            return self.tables[CLASS_TABLES][kind]
        return self.tables[SUBROUTINE_TABLES][kind]
