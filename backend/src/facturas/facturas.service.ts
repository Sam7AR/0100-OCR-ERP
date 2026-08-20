import { Injectable, NotFoundException } from '@nestjs/common';
import { PrismaService } from '../prisma/prisma.service';
import { CreateFacturaDto } from './dto/create-factura.dto';
import { UpdateFacturaDto } from './dto/update-factura.dto';

@Injectable()
export class FacturasService {
  constructor(private readonly prisma: PrismaService) {}

  create(createFacturaDto: CreateFacturaDto) {
    return this.prisma.factura.create({
      data: {
        ...createFacturaDto,
        createdAt: createFacturaDto.createdAt ?? new Date().toISOString(),
      },
    });
  }

  findAll() {
    return this.prisma.factura.findMany();
  }

  async findOne(id: number) {
    const factura = await this.prisma.factura.findUnique({ where: { id } });
    if (!factura) {
      throw new NotFoundException(`Factura con id ${id} no encontrada`);
    }
    return factura;
  }

  async update(id: number, updateFacturaDto: UpdateFacturaDto) {
    await this.findOne(id);
    return this.prisma.factura.update({
      where: { id },
      data: updateFacturaDto,
    });
  }

  async remove(id: number) {
    await this.findOne(id);
    return this.prisma.factura.delete({ where: { id } });
  }
}
