# EventHub - Sistema de gerenciamento de venda de Ingressos em diferentes tipos de Eventos

## Descrição: 
Diversas áreas de eventos como shows, cinemas e estádios esportivos enfrentam o grande desafio de organizar a gestão de assentos, controlar a venda de ingressos e diferenciar os valores de acordo com o tipo de ingresso adquirido para organizar o público corretamente.

A falta de um sistema integrado pode causar problemas como vendas duplicadas, dificuldade no controle dos assentos disponíveis e falhas no registro das compras.

Por isso, o nosso projeto tem como objetivo desenvolver um sistema para auxiliar no gerenciamento de eventos, permitindo controlar salas, assentos, diferentes tipos de eventos, ingressos, clientes e vendas. 

---

## Funcionalidades:
### Gestão de Salas e Assentos
- Criação de salas com diferentes quantidades de fileiras e assentos;
- Geração, controle de status e mapa interativo dos assentos de cada sala;
- Consulta de assentos disponíveis em tempo real;
- Atualização automática do status do assento para ocupado após a confirmação do pagamento (e liberação em caso de cancelamento).

### Eventos e Ingressos
- Cadastro e consulta de diferentes tipos de eventos (shows, cinema/filmes e eventos esportivos);
- Criação e emissão de comprovante de ingressos nas modalidades Inteira, Meia-entrada e VIP;
- Cálculo automático do preço do ingresso de acordo com a modalidade escolhida.

### Clientes e Processo de Venda
- Cadastro e gerenciamento de clientes;
- Carrinho de compras permitindo a criação de vendas com um ou mais ingressos, com opção de adição e remoção de itens;
- Cálculo automático do valor total da venda;
- Controle e confirmação simulada do status de pagamento;
- Consulta ao histórico de vendas e opção de cancelamento com estorno/liberação dos assentos.

### Relatórios, Indicadores e Persistência
- Dashboard gerencial com indicadores de desempenho e faturamento;
- Emissão e exportação de recibos de venda em formato TXT;
- Exportação de relatórios gerenciais em formato CSV;
- Armazenamento permanente dos dados utilizando banco de dados SQLite.

---

## Tecnologias e Bibliotecas

O sistema foi desenvolvido em **Python**, utilizando o **VS Code** como ambiente de desenvolvimento. O controle de versão foi realizado com **Git**, e o código-fonte foi armazenado em um repositório no **GitHub** para o acompanhamento das alterações.

O projeto foi construído integralmente com a **biblioteca padrão do Python**, dispensando a instalação de pacotes externos:

### Interface Gráfica
- **Tkinter:** construção da interface gráfica desktop;
- **Ttk:** componentes visuais e estilização da aplicação.

### Persistência e Exportação de Dados
- **SQLite3:** banco de dados relacional para armazenamento permanente;
- **CSV:** exportação de relatórios gerenciais.

### Arquitetura e Orientação a Objetos
- **ABC:** implementação das classes abstratas `Evento` e `Ingresso` por meio de `ABC` e `abstractmethod`.

### Utilitários e Manipulação de Dados
- **Pathlib:** gerenciamento de caminhos e arquivos do sistema;
- **Datetime:** manipulação de datas e horários;
- **UUID:** geração de identificadores únicos;
- **Math:** validação de valores numéricos.

---
