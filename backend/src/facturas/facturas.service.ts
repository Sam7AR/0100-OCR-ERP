import {
  BadRequestException,
  Injectable,
  NotFoundException,
} from '@nestjs/common';
import { PrismaService } from '../prisma/prisma.service';
import { UploadsService } from '../uploads/uploads.service';
import { CreateFacturaDto } from './dto/create-factura.dto';
import { UpdateFacturaDto } from './dto/update-factura.dto';

@Injectable()
export class FacturasService {
  constructor(
    private readonly prisma: PrismaService,
    private readonly uploadsService: UploadsService,
  ) {}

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

  async uploadFacturas(files: Express.Multer.File[]) {
    if (!files || files.length === 0) {
      throw new BadRequestException('No se recibió ningún archivo');
    }

    const saved: { originalname: string; archivoPath: string }[] = [];
    try {
      for (const file of files) {
        const archivoPath = await this.uploadsService.saveFile(file);
        saved.push({ originalname: file.originalname, archivoPath });
      }

      const createdAt = new Date().toISOString();
      return await this.prisma.$transaction(
        saved.map((s) =>
          this.prisma.factura.create({
            data: {
              archivoOriginal: s.originalname,
              archivoPath: s.archivoPath,
              status: 'pending',
              jsonData: '{}',
              createdAt,
            },
          }),
        ),
      );
    } catch (err) {
      await Promise.all(
        saved.map((s) => this.uploadsService.deleteFile(s.archivoPath)),
      );
      throw err;
    }
  }

  async getArchivo(id: number) {
    const factura = await this.findOne(id);
    if (!factura.archivoPath) {
      throw new NotFoundException('La factura no tiene archivo asociado');
    }
    return {
      archivoPath: factura.archivoPath,
      contentType: this.uploadsService.contentTypeFor(factura.archivoPath),
      buffer: await this.uploadsService.read(factura.archivoPath),
    };
  }

  async update(id: number, updateFacturaDto: UpdateFacturaDto) {
    await this.findOne(id);
    return this.prisma.factura.update({
      where: { id },
      data: updateFacturaDto,
    });
  }

  async remove(id: number) {
    const factura = await this.findOne(id);
    const deleted = await this.prisma.factura.delete({ where: { id } });
    await this.uploadsService.deleteFile(factura.archivoPath);
    return deleted;
  }
}
