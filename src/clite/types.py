"""Descritores de tipo da linguagem (primitivos, void e classes)."""

from typing import Literal

type PrimitiveType = Literal["int", "float", "char", "bool"]
type ClassType = str
type ReturnType = PrimitiveType | Literal["void"] | ClassType
type TypeName = PrimitiveType | ClassType
